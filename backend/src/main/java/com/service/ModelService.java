package com.service;

import com.dao.ModelRepository;
import com.entity.Model;
import com.entity.vo.EditModel;
import com.entity.vo.PageResult;
import com.exception.BusinessException;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;
import reactor.core.scheduler.Schedulers;

import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class ModelService {

    private final ModelRepository modelRepository;
    private static final DateTimeFormatter DATE_FORMATTER = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

    public Mono<List<EditModel>> listOnlineModels() {
        return Mono.fromCallable(() -> modelRepository.findByStatus(1))
                .subscribeOn(Schedulers.boundedElastic())
                .map(list -> list.stream().map(this::toEditModel).collect(Collectors.toList()));
    }

    public Mono<com.entity.Model> getModelByName(String name) {
        return Mono.fromCallable(() -> modelRepository.findByName(name).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(m -> {
                    if (m == null) return Mono.error(new BusinessException(404, "模型不存在"));
                    return Mono.just(m);
                });
    }

    public Mono<com.entity.Model> getModelById(Long id) {
        return Mono.fromCallable(() -> modelRepository.findById(id).orElse(null))
                .subscribeOn(Schedulers.boundedElastic())
                .flatMap(m -> {
                    if (m == null) return Mono.error(new BusinessException(404, "模型不存在"));
                    return Mono.just(m);
                });
    }

    public Mono<PageResult<EditModel>> listAllModels(int page, int pageSize, String keyword) {
        return Mono.fromCallable(() -> {
            Pageable pageable = PageRequest.of(page - 1, pageSize, Sort.by(Sort.Direction.ASC, "id"));

            Page<Model> modelPage;
            if (keyword != null && !keyword.isEmpty()) {
                modelPage = modelRepository.findByNameContaining(keyword, pageable);
            } else {
                modelPage = modelRepository.findAll(pageable);
            }

            List<EditModel> list = modelPage.getContent().stream().map(this::toEditModel).collect(Collectors.toList());

            return PageResult.of(list, page, pageSize, modelPage.getTotalElements());
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Model> createModel(Model model) {
        return Mono.fromCallable(() -> {
            if (modelRepository.findByName(model.getName()).isPresent()) {
                throw new BusinessException(409, "模型名称已存在");
            }
            return modelRepository.save(model);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Model> updateModel(Long id, Model model) {
        return Mono.fromCallable(() -> {
            Model existing = modelRepository.findById(id)
                    .orElseThrow(() -> new BusinessException(404, "模型不存在"));
            if (!existing.getName().equals(model.getName()) && modelRepository.findByName(model.getName()).isPresent()) {
                throw new BusinessException(409, "模型名称已存在");
            }
            existing.setName(model.getName());
            existing.setDescription(model.getDescription());
            existing.setStatus(model.getStatus());
            existing.setEndpointUrl(model.getEndpointUrl());
            existing.setBatchSize(model.getBatchSize());
            return modelRepository.save(existing);
        }).subscribeOn(Schedulers.boundedElastic());
    }

    public Mono<Void> deleteModel(Long id) {
        return Mono.fromCallable(() -> {
            Model existing = modelRepository.findById(id)
                    .orElseThrow(() -> new BusinessException(404, "模型不存在"));
            modelRepository.delete(existing);
            return null;
        }).subscribeOn(Schedulers.boundedElastic()).then();
    }

    private EditModel toEditModel(Model m) {
        EditModel em = new EditModel();
        em.setId(m.getId());
        em.setName(m.getName());
        em.setDescription(m.getDescription());
        em.setStatus(m.getStatus());
        em.setEndpointUrl(m.getEndpointUrl());
        em.setBatchSize(m.getBatchSize());
        em.setCreatedAt(m.getCreatedAt() != null ? m.getCreatedAt().format(DATE_FORMATTER) : null);
        em.setUpdatedAt(m.getUpdatedAt() != null ? m.getUpdatedAt().format(DATE_FORMATTER) : null);
        return em;
    }
}
