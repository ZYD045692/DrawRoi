package com.controller;

import com.entity.vo.AuthResponse;
import com.entity.vo.R;
import com.entity.vo.RefreshTokenRequest;
import com.entity.vo.UserInfo;
import com.service.UserService;
import com.annotation.CurrentUser;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.Data;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Mono;

@RestController
@RequestMapping("/auth")
@Tag(name = "认证模块", description = "用户注册、登录、信息管理等")
@RequiredArgsConstructor
public class AuthController {

    private final UserService userService;

    @PostMapping("/register")
    @Operation(summary = "用户注册")
    public Mono<R<AuthResponse>> register(@RequestBody RegisterRequest req) {
        return userService.register(req.getName(), req.getEmail(), req.getPassword())
                .map(R::created);
    }

    @PostMapping("/login")
    @Operation(summary = "用户登录")
    public Mono<R<AuthResponse>> login(@RequestBody LoginRequest req) {
        return userService.login(req.getEmail(), req.getPassword())
                .map(R::ok);
    }

    @PostMapping("/logout")
    @Operation(summary = "退出登录")
    public Mono<R<Void>> logout() {
        return Mono.just(R.ok());
    }

    @PostMapping("/refresh")
    @Operation(summary = "刷新用户访问令牌")
    public Mono<R<AuthResponse>> refresh(@RequestBody RefreshTokenRequest req) {
        return userService.refreshToken(req.getRefreshToken())
                .map(R::ok);
    }

    @GetMapping("/me")
    @Operation(summary = "获取当前用户信息")
    public Mono<R<UserInfo>> me(@CurrentUser Long userId) {
        return userService.getUserInfo(userId).map(R::ok);
    }

    @PutMapping("/me")
    @Operation(summary = "更新当前用户信息")
    public Mono<R<UserInfo>> updateMe(@CurrentUser Long userId, @RequestBody UpdateUserRequest req) {
        return userService.updateUser(userId, req.getName(), req.getAvatar()).map(R::ok);
    }

    @Data
    public static class RegisterRequest {
        private String name;
        private String email;
        private String password;
    }

    @Data
    public static class LoginRequest {
        private String email;
        private String password;
    }

    @Data
    public static class UpdateUserRequest {
        private String name;
        private String avatar;
    }

}
