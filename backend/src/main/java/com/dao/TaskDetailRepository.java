package com.dao;

import com.entity.TaskDetail;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface TaskDetailRepository extends JpaRepository<TaskDetail, Long> {
    List<TaskDetail> findByTaskId(Long taskId);

    void deleteByTaskId(Long taskId);
}
