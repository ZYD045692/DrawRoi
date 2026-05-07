package com.dao;

import com.entity.Model;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface ModelRepository extends JpaRepository<Model, Long> {
    List<Model> findByStatus(Integer status);

    Optional<Model> findByName(String name);

    Page<Model> findByNameContaining(String name, Pageable pageable);
}
