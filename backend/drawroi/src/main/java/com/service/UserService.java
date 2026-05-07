package com.service;

import com.dao.UserRepository;
import com.entity.User;
import com.entity.vo.AuthResponse;
import com.entity.vo.UserInfo;
import com.exception.BusinessException;
import com.utils.JwtUtil;
import com.utils.NameUtil;
import com.utils.PasswordUtil;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

@Service
@RequiredArgsConstructor
public class UserService {

    private final UserRepository userRepository;
    private final PasswordUtil passwordUtil;
    private final JwtUtil jwtUtil;
    private final ApiKeyService apiKeyService;

    public Mono<AuthResponse> register(String name, String email, String password) {
        return Mono.fromCallable(() -> userRepository.existsByEmail(email))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(exists -> {
                    if (exists) {
                        return Mono.error(new BusinessException(400, "邮箱已被注册"));
                    }
                    String[] names = NameUtil.parseName(name);
                    User user = new User();
                    user.setName(name);
                    user.setFirstName(names[0]);
                    user.setLastName(names[1]);
                    user.setEmail(email);
                    user.setPasswordHash(passwordUtil.hash(password));

                    return Mono.fromCallable(() -> userRepository.save(user))
                            .subscribeOn(Schedulers.boundedElastic())
                            .flatMap(saved -> apiKeyService.createApiKey(saved.getId(), "default")
                                    .map(key -> {
                                        AuthResponse resp = new AuthResponse();
                                        resp.setId(String.valueOf(saved.getId()));
                                        resp.setName(saved.getName());
                                        resp.setFirstName(saved.getFirstName());
                                        resp.setLastName(saved.getLastName());
                                        resp.setEmail(saved.getEmail());
                                        resp.setToken(jwtUtil.generateToken(saved.getId()));
                                        resp.setRefreshToken(jwtUtil.generateRefreshToken(saved.getId()));
                                        return resp;
                                    }));
                });
    }

    public Mono<AuthResponse> login(String email, String password) {
        return Mono.fromCallable(() -> userRepository.findByEmail(email))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(optional -> {
                    if (optional.isEmpty()) {
                        return Mono.error(new BusinessException(401, "邮箱或密码错误"));
                    }
                    User user = optional.get();
                    if (!passwordUtil.verify(password, user.getPasswordHash())) {
                        return Mono.error(new BusinessException(401, "邮箱或密码错误"));
                    }
                    AuthResponse resp = new AuthResponse();
                    resp.setId(String.valueOf(user.getId()));
                    resp.setName(user.getName());
                    resp.setFirstName(user.getFirstName());
                    resp.setLastName(user.getLastName());
                    resp.setEmail(user.getEmail());
                    resp.setAvatar(user.getAvatarUrl());
                    resp.setToken(jwtUtil.generateToken(user.getId()));
                    resp.setRefreshToken(jwtUtil.generateRefreshToken(user.getId()));
                    return Mono.just(resp);
                });
    }

    public Mono<UserInfo> getUserInfo(Long userId) {
        return Mono.fromCallable(() -> userRepository.findById(userId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(user -> {
                    if (user == null) return Mono.error(new BusinessException(404, "用户不存在"));
                    return Mono.just(toUserInfo(user));
                });
    }

    public Mono<UserInfo> updateUser(Long userId, String name, String avatar) {
        return Mono.fromCallable(() -> userRepository.findById(userId).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(user -> {
                    if (user == null) return Mono.error(new BusinessException(404, "用户不存在"));
                    if (name != null && !name.isEmpty()) {
                        user.setName(name);
                        String[] names = NameUtil.parseName(name);
                        user.setFirstName(names[0]);
                        user.setLastName(names[1]);
                    }
                    if (avatar != null) {
                        user.setAvatarUrl(avatar);
                    }
                    return Mono.fromCallable(() -> userRepository.save(user))
                            .subscribeOn(Schedulers.boundedElastic())
                            .map(this::toUserInfo);
                });
    }

    public Mono<AuthResponse> refreshToken(String refreshToken) {
        return Mono.fromCallable(() -> {
            if (!jwtUtil.validateToken(refreshToken)) {
                throw new BusinessException(401, "Refresh Token 无效或已过期");
            }
            Long userId = jwtUtil.getUserIdFromToken(refreshToken);
            User user = userRepository.findById(userId).orElse(null);
            if (user == null) {
                throw new BusinessException(401, "用户不存在");
            }
            AuthResponse resp = new AuthResponse();
            resp.setId(String.valueOf(user.getId()));
            resp.setName(user.getName());
            resp.setFirstName(user.getFirstName());
            resp.setLastName(user.getLastName());
            resp.setEmail(user.getEmail());
            resp.setAvatar(user.getAvatarUrl());
            resp.setToken(jwtUtil.generateToken(user.getId()));
            resp.setRefreshToken(jwtUtil.generateRefreshToken(user.getId()));
            return resp;
        }).subscribeOn(Schedulers.boundedElastic());
    }

    private UserInfo toUserInfo(User user) {
        UserInfo info = new UserInfo();
        info.setId(String.valueOf(user.getId()));
        info.setName(user.getName());
        info.setFirstName(user.getFirstName());
        info.setLastName(user.getLastName());
        info.setEmail(user.getEmail());
        info.setAvatar(user.getAvatarUrl());
        return info;
    }
}
