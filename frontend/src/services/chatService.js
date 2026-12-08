import api from "./api";

export const sendChatMessage = async (
    question,
    sessionId = "default"
) => {
    const response = await api.post("/chat", {
        question: question,
        session_id: sessionId,
    });

    return response.data;
};