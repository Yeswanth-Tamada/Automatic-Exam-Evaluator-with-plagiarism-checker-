import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const Navbar = () => {
	const { user, logout } = useAuth();
	const navigate = useNavigate();

	return (
		<nav className="bg-gray-900 text-white px-6 py-3 flex items-center justify-between">
			<div className="flex items-center space-x-6">
				<span className="font-bold text-xl tracking-wide">AI Eval System</span>
				<Link to="/" className="hover:underline">Dashboard</Link>
				{(user?.role === "admin" || user?.role === "teacher") && (
					<Link to="/exams/create" className="hover:underline">Create Exam</Link>
				)}
			</div>
			<div className="flex items-center space-x-4">
				{user && (
					<span className="text-sm">
						{user.full_name} <span className="bg-blue-700 text-white px-2 py-0.5 rounded ml-2 text-xs uppercase">{user.role}</span>
					</span>
				)}
				<button
					onClick={logout}
					className="ml-4 bg-red-600 hover:bg-red-700 text-white px-3 py-1 rounded"
				>
					Logout
				</button>
			</div>
		</nav>
	);
};

export default Navbar;
