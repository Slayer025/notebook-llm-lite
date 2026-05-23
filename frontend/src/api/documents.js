import client from "./client";

export async function getDocuments() {

  const response = await client.get("/documents");

  return response.data;
}