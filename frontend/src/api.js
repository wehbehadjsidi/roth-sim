import axios from "axios";

// Backend base URL (FastAPI on uvicorn)
const BASE_URL = "http://127.0.0.1:8000";

export async function simulateTraditionalVsRoth(payload) {
  const res = await axios.post(
    `${BASE_URL}/simulate/traditional-vs-roth`,
    payload
  );
  return res.data;
}

export async function simulateWsjBaseline(payload) {
  const res = await axios.post(`${BASE_URL}/simulate/wsj-baseline`, payload);
  return res.data;
}