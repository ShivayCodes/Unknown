package com.example.chatbot;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.function.Consumer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class ChatClient implements AutoCloseable {
    private final URI baseUrl;
    private final HttpClient httpClient;
    private String sessionId;

    public ChatClient(String baseUrl) {
        this.baseUrl = URI.create(baseUrl.replaceAll("/$", ""));
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(15))
                .build();
    }

    public void stream(String message, Consumer<String> onChunk) throws IOException, InterruptedException {
        String requestBody = "{\"message\":" + jsonString(message)
                + (sessionId == null ? "" : ",\"session_id\":" + jsonString(sessionId))
                + "}";
        HttpRequest request = HttpRequest.newBuilder(baseUrl.resolve("/api/chat/stream"))
                .timeout(Duration.ofMinutes(5))
                .header("Content-Type", "application/json")
                .header("Accept", "text/event-stream")
                .POST(HttpRequest.BodyPublishers.ofString(requestBody))
                .build();

        HttpResponse<java.io.InputStream> response =
                httpClient.send(request, HttpResponse.BodyHandlers.ofInputStream());
        if (response.statusCode() >= 400) {
            throw new IOException("Backend returned HTTP " + response.statusCode());
        }

        try (BufferedReader reader = new BufferedReader(
                new InputStreamReader(response.body(), StandardCharsets.UTF_8))) {
            String event = "message";
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.startsWith("event: ")) {
                    event = line.substring(7);
                } else if (line.startsWith("data: ")) {
                    String data = line.substring(6);
                    if ("message".equals(event)) {
                        onChunk.accept(jsonStringValue(data));
                    } else if ("done".equals(event)) {
                        Matcher matcher = Pattern.compile("\"session_id\":\"([^\"]+)\"").matcher(data);
                        if (matcher.find()) sessionId = matcher.group(1);
                    } else if ("error".equals(event)) {
                        throw new IOException("Model error: " + jsonStringValue(data));
                    }
                }
            }
        }
    }

    public void reset() throws IOException, InterruptedException {
        if (sessionId == null) return;
        String body = "{\"session_id\":" + jsonString(sessionId) + "}";
        HttpRequest request = HttpRequest.newBuilder(baseUrl.resolve("/api/reset"))
                .timeout(Duration.ofSeconds(30))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response =
                httpClient.send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() >= 400) {
            throw new IOException("Backend returned HTTP " + response.statusCode());
        }
        sessionId = null;
    }

    private static String jsonString(String value) {
        return "\"" + value
                .replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\n", "\\n")
                .replace("\r", "\\r")
                .replace("\t", "\\t") + "\"";
    }

    private static String jsonStringValue(String json) {
        String value = json;
        if (value.length() >= 2 && value.startsWith("\"") && value.endsWith("\"")) {
            value = value.substring(1, value.length() - 1);
        }
        return value
                .replace("\\n", "\n")
                .replace("\\r", "\r")
                .replace("\\t", "\t")
                .replace("\\\"", "\"")
                .replace("\\\\", "\\");
    }

    @Override
    public void close() {
        // HttpClient does not own resources requiring explicit closure.
    }
}
