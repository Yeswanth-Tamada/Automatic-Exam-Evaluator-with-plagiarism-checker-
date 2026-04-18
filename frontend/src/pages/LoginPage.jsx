import React, { useState } from "react";
import { useAuth } from "../context/AuthContext";
import { useNavigate } from "react-router-dom";

const LoginPage = () => {
	const { login, loading } = useAuth();
	const navigate = useNavigate();
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const [error, setError] = useState("");

	const handleSubmit = async (e) => {
		e.preventDefault();
		setError("");
		const res = await login(email, password);
		if (res.success) {
			navigate("/");
		} else {
			setError(res.message);
		}
	};

	return (
		<div className="min-h-screen flex items-center justify-center bg-gray-100">
			<div className="bg-white p-8 rounded shadow-md w-full max-w-md">
				<h2 className="text-2xl font-bold mb-6 text-center">Sign in to AI Eval System</h2>
				<form onSubmit={handleSubmit} className="space-y-4">
					<div>
						<label className="block text-gray-700">Email</label>
						<input
							type="email"
							className="w-full px-3 py-2 border rounded focus:outline-none focus:ring focus:border-blue-400"
							value={email}
							onChange={(e) => setEmail(e.target.value)}
							required
							autoFocus
						/>
					</div>
					<div>
						<label className="block text-gray-700">Password</label>
						<input
							type="password"
							className="w-full px-3 py-2 border rounded focus:outline-none focus:ring focus:border-blue-400"
							value={password}
							onChange={(e) => setPassword(e.target.value)}
							required
						/>
					</div>
					{error && (
						<div className="text-red-600 text-sm text-center">{error}</div>
					)}
					<button
						type="submit"
						className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 flex items-center justify-center"
						disabled={loading}
					>
						{loading ? (
							<span className="animate-spin h-5 w-5 mr-2 border-b-2 border-white rounded-full inline-block"></span>
						) : null}
						{loading ? "Signing in..." : "Sign In"}
					</button>
				</form>
			</div>
		</div>
	);
};

export default LoginPage;
