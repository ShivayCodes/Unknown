package com.example.chatbot;

import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        String baseUrl = System.getenv().getOrDefault("CHAT_BACKEND_URL", "http://localhost:8000");

        try (Scanner scanner = new Scanner(System.in);
             ChatClient client = new ChatClient(baseUrl)) {
            System.out.println("AI Chatbot CLI");
            System.out.println("Commands: /reset  /exit");

            while (true) {
                System.out.print("\nYou: ");
                if (!scanner.hasNextLine()) break;
                String input = scanner.nextLine().trim();
                if (input.isEmpty()) continue;

                if (input.equalsIgnoreCase("/exit")) break;
                if (input.equalsIgnoreCase("/reset")) {
                    try {
                        client.reset();
                        System.out.println("Conversation reset.");
                    } catch (Exception exc) {
                        System.out.println("Reset failed: " + exc.getMessage());
                    }
                    continue;
                }

                System.out.print("AI: ");
                try {
                    client.stream(input, chunk -> System.out.print(chunk));
                    System.out.println();
                } catch (Exception exc) {
                    System.out.println("\nRequest failed: " + exc.getMessage());
                }
            }
        }
    }
}
