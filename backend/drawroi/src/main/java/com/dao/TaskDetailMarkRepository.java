package com.dao;

import com.entity.TaskDetailMark;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface TaskDetailMarkRepository extends JpaRepository<TaskDetailMark, Long> {
    Optional<TaskDetailMark> findByTaskDetailId(Long taskDetailId);

    List<TaskDetailMark> findByTaskId(Long taskId);

    List<TaskDetailMark> findByTaskDetailIdIn(List<Long> taskDetailIds);

    boolean existsByTaskDetailId(Long taskDetailId);

    @Query("SELECT m FROM TaskDetailMark m " +
            "JOIN com.entity.Task t ON t.id = m.taskId " +
            "JOIN com.entity.Model mo ON mo.id = t.modelId " +
            "WHERE (:taskName IS NULL OR t.name LIKE %:taskName%) " +
            "AND (:modelName IS NULL OR mo.name LIKE %:modelName%)")
    Page<TaskDetailMark> findByFilters(@Param("taskName") String taskName,
                                       @Param("modelName") String modelName,
                                       Pageable pageable);
}
