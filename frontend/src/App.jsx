import React from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import ExamCreatePage from "./pages/ExamCreatePage";
import UploadPage from "./pages/UploadPage";
import ResultsPage from "./pages/ResultsPage";

const App = () => (
	<Router>
		<AuthProvider>
			<Routes>
				<Route path="/login" element={<LoginPage />} />

				<Route element={<ProtectedRoute />}>
					<Route path="/" element={<DashboardPage />} />
				</Route>

				<Route element={<ProtectedRoute allowedRoles={["admin", "teacher"]} />}>
					<Route path="/exams/create" element={<ExamCreatePage />} />
					<Route path="/exams/:examId/upload" element={<UploadPage />} />
					<Route path="/exams/:examId/results" element={<ResultsPage />} />
				</Route>

				<Route path="*" element={<Navigate to="/" replace />} />
			</Routes>
		</AuthProvider>
	</Router>
);

export default App;
