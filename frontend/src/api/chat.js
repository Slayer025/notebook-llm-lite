import client from "./client";

export async function sendMessage(question) {

  const response = await client.post("/chat", {
    question,
  });

  return response.data;
}