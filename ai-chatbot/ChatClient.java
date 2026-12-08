package com.example.chatbot;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpResponse.BodyHandlers;
import java.time.Duration;
import java.util.Iterator;
import java.util.Map;
import java.util.function.Consumer;
import java.util.stream.Stream;

/** Thin HTTP client for the Python chatbot backend. */
public class ChatClient {
    private final HttpClient http = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10)).build();
    private final ObjectMapper json = new ObjectMapper();
    private final String baseUrl;
    private final String sessionId;

    public ChatClient(String baseUrl, String sessionId) {
        this.baseUrl = baseUrl.replaceAll("/+$", "");
        this.sessionId = sessionId;
    }

    private HttpRequest post(String path, String message) throws IOException {
        String body = json.writeValueAsString(Map.of("session_id", sessionId, "message", message));
        return HttpRequest.newBuilder(URI.create(baseUrl + path))
                .timeout(Duration.ofSeconds(120))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
    }

    /** One-shot request: returns the full reply. */
    public String chat(String message) throws IOException, InterruptedException {
        HttpResponse<String> res = http.send(post("/api/chat", message), BodyHandlers.ofString());
        if (res.statusCode() != 200) {
            throw new IOException("HTTP " + res.statusCode() + ": " + res.body());
        }
        return json.readTree(res.body()).path("reply").asText();
    }

    /** Streaming request: calls onText for each chunk as it arrives. */
    public void stream(String message, Consumer<String> onText) throws IOException, InterruptedException {
        HttpResponse<Stream<String>> res = http.send(post("/api/chat/stream", message), BodyHandlers.ofLines());
        if (res.statusCode() != 200) {
            throw new IOException("HTTP " + res.statusCode());
        }
        try (Stream<String> lines = res.body()) {
            Iterator<String> it = lines.iterator();
            while (it.hasNext()) {
                String line = it.next();
                if (!line.startsWith("data: ")) continue;
                String data = line.substring(6);
                if (data.equals("[DONE]")) break;
                JsonNode node = json.readTree(data);
                if (node.has("error")) throw new IOException(node.get("error").asText());
                onText.accept(node.path("text").asText());
            }
        }
    }

    public void reset() throws IOException, InterruptedException {
        HttpRequest req = HttpRequest.newBuilder(URI.create(baseUrl + "/api/sessions/" + sessionId))
                .DELETE().build();
        http.send(req, BodyHandlers.discarding());
    }
}
