
import axios from "axios";

const api = axios.create({
    baseURL:
        import.meta.env.VITE_API_BASE_URL ||
        (import.meta.env.PROD
            ? "/api"
            : "http://127.0.0.1:5000/api"),

    headers: {
        "Content-Type": "application/json",
    },

    timeout: 30000,
});

export default api;
