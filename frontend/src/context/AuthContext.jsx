import React, { createContext, useContext, useState, useEffect } from "react";
import axiosInstance from "../api/axiosInstance";
import { useNavigate } from "react-router-dom";

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
	const [user, setUser] = useState(null);
	const [token, setToken] = useState(null);
	const [loading, setLoading] = useState(true);
	const navigate = useNavigate();

	// Restore auth state from localStorage
	useEffect(() => {
		const storedToken = localStorage.getItem("token");
		const storedUser = localStorage.getItem("user");
		if (storedToken && storedUser) {
			setToken(storedToken);
			setUser(JSON.parse(storedUser));
		}
		setLoading(false);
	}, []);

	const login = async (email, password) => {
		setLoading(true);
		try {
			const res = await axiosInstance.post("/auth/login", { email, password });
			const accessToken = res.data.access_token;
			localStorage.setItem("token", accessToken);
			setToken(accessToken);
			// Fetch user info
			const meRes = await axiosInstance.get("/auth/me");
			localStorage.setItem("user", JSON.stringify(meRes.data));
			setUser(meRes.data);
			setLoading(false);
			return { success: true };
		} catch (err) {
			setLoading(false);
			return { success: false, message: err.response?.data?.detail || "Login failed" };
		}
	};

	const logout = () => {
		localStorage.clear();
		setUser(null);
		setToken(null);
		setLoading(false);
		navigate("/login");
	};

	return (
		<AuthContext.Provider value={{ user, token, loading, login, logout }}>
			{children}
		</AuthContext.Provider>
	);
};

export const useAuth = () => useContext(AuthContext);
