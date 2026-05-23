import client from "./client";

export async function uploadFile(file) {
  const formData = new FormData();
  formData.append("file", file);

  const res = await client.post("/upload", formData);

  return res.data;
}