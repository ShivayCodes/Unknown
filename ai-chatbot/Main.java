package com.example.chatbot;

import java.util.Scanner;
import java.util.UUID;

/** Command-line chat. Commands: /reset, /exit */
public class Main {
    public static void main(String[] args) throws Exception {
        String url = System.getenv().getOrDefault("CHATBOT_URL", "http://localhost:8000");
        ChatClient client = new ChatClient(url, UUID.randomUUID().toString());
        Scanner in = new Scanner(System.in);
        System.out.println("Connected to " + url + ". Type /reset to start over, /exit to quit.");

        while (true) {
            System.out.print("\nyou> ");
            if (!in.hasNextLine()) break;
            String line = in.nextLine().trim();
            if (line.isEmpty()) continue;
            if (line.equals("/exit")) break;
            if (line.equals("/reset")) { client.reset(); System.out.println("Conversation cleared."); continue; }

            System.out.print("bot> ");
            try {
                client.stream(line, chunk -> { System.out.print(chunk); System.out.flush(); });
                System.out.println();
            } catch (Exception e) {
                System.out.println("\n[error] " + e.getMessage());
            }
        }
    }
}
