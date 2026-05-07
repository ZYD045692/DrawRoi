package com.service;

import com.entity.vo.R;
import com.entity.vo.TaskStatusResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.socket.WebSocketSession;
import reactor.core.publisher.Mono;
import tools.jackson.databind.json.JsonMapper;

import java.util.List;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;

@Service
@RequiredArgsConstructor
public class TaskProgressPublisher {

    private final JsonMapper jsonMapper;
    private final ConcurrentHashMap<Long, List<WebSocketSession>> subscribers = new ConcurrentHashMap<>();

    public void subscribe(Long taskId, WebSocketSession session) {
        subscribers.computeIfAbsent(taskId, k -> new CopyOnWriteArrayList<>()).add(session);
    }

    public void unsubscribe(Long taskId, WebSocketSession session) {
        List<WebSocketSession> sessions = subscribers.get(taskId);
        if (sessions != null) {
            sessions.remove(session);
            if (sessions.isEmpty()) {
                subscribers.remove(taskId);
            }
        }
    }

    public void publish(Long taskId, TaskStatusResponse status) {
        List<WebSocketSession> sessions = subscribers.get(taskId);
        if (sessions == null || sessions.isEmpty()) {
            return;
        }
        try {
            String json = jsonMapper.writeValueAsString(R.ok(status));
            sessions.forEach(session -> {
                if (session.isOpen()) {
                    session.send(Mono.just(session.textMessage(json))).subscribe();
                }
            });
        } catch (Exception e) {
            // ignore serialization errors
        }
    }
}
