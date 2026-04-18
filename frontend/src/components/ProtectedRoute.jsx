import React from "react";
import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const Spinner = () => (
	<div className="flex items-center justify-center h-screen">
		<div className="animate-spin rounded-full h-12 w-12 border-b-2 border-gray-900"></div>
	</div>
);

const ProtectedRoute = ({ allowedRoles }) => {
	const { user, token, loading } = useAuth();

	if (loading) return <Spinner />;
	if (!token) return <Navigate to="/login" replace />;
	if (allowedRoles && user && !allowedRoles.includes(user.role)) {
		return (
			<div className="flex items-center justify-center h-screen">
				<div className="text-2xl font-semibold text-red-600">403 Forbidden</div>
			</div>
		);
	}
	return <Outlet />;
};

export default ProtectedRoute;
