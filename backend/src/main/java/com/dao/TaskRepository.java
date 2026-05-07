package com.dao;

import com.entity.Task;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface TaskRepository extends JpaRepository<Task, Long> {

    Optional<Task> findByIdAndUserId(Long id, Long userId);

    @Query("SELECT t FROM Task t JOIN com.entity.Model m ON m.id = t.modelId " +
            "WHERE t.userId = :userId " +
            "AND (:taskType IS NULL OR t.taskType = :taskType) " +
            "AND (:status IS NULL OR t.status = :status) " +
            "AND (:keyword IS NULL OR t.name LIKE %:keyword%) " +
            "AND (:id IS NULL OR t.id = :id) " +
            "AND (:modelName IS NULL OR m.name LIKE %:modelName%)")
    Page<Task> findByFilters(@Param("userId") Long userId,
                             @Param("taskType") String taskType,
                             @Param("status") Integer status,
                             @Param("keyword") String keyword,
                             @Param("id") Long id,
                             @Param("modelName") String modelName,
                             Pageable pageable);

    @Query("SELECT t FROM Task t JOIN com.entity.Model m ON m.id = t.modelId " +
            "WHERE (:taskType IS NULL OR t.taskType = :taskType) " +
            "AND (:status IS NULL OR t.status = :status) " +
            "AND (:keyword IS NULL OR t.name LIKE %:keyword%) " +
            "AND (:id IS NULL OR t.id = :id) " +
            "AND (:modelName IS NULL OR m.name LIKE %:modelName%)")
    Page<Task> findByFiltersAllUsers(@Param("taskType") String taskType,
                                     @Param("status") Integer status,
                                     @Param("keyword") String keyword,
                                     @Param("id") Long id,
                                     @Param("modelName") String modelName,
                                     Pageable pageable);

    Page<Task> findByUserId(Long userId, Pageable pageable);

    long countByUserId(Long userId);

    long countByTaskType(String taskType);

    long countByStatus(Integer status);

    @Query("SELECT m.name, COUNT(t) FROM Task t JOIN com.entity.Model m ON m.id = t.modelId GROUP BY m.name ORDER BY COUNT(t) DESC")
    List<Object[]> countTasksGroupByModelName();
}
