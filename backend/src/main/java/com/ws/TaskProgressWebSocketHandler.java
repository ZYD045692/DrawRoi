package com.ws;

import com.service.TaskProgressPublisher;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Component;
import org.springframework.web.reactive.socket.WebSocketHandler;
import org.springframework.web.reactive.socket.WebSocketSession;
import reactor.core.publisher.Mono;

@Component
@RequiredArgsConstructor
public class TaskProgressWebSocketHandler implements WebSocketHandler {

    private final TaskProgressPublisher publisher;

    @Override
    public Mono<Void> handle(WebSocketSession session) {
        String path = session.getHandshakeInfo().getUri().getPath();
        Long taskId = extractTaskId(path);
        if (taskId == null) {
            return session.close();
        }

        publisher.subscribe(taskId, session);

        return session.receive()
                .doFinally(signalType -> publisher.unsubscribe(taskId, session))
                .then();
    }

    private Long extractTaskId(String path) {
        String prefix = "/ws/tasks/";
        if (path.startsWith(prefix)) {
            try {
                return Long.valueOf(path.substring(prefix.length()));
            } catch (NumberFormatException e) {
                return null;
            }
        }
        return null;
    }
}
