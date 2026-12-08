import api from "./api";

export const researchCompany = async (symbol) => {
    const response = await api.post("/research", {
        symbol: symbol,
    });

    return response.data;
};