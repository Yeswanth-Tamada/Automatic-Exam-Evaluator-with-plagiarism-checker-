import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import axiosInstance from "../api/axiosInstance";
import ExamCard from "../components/ExamCard";

const DashboardPage = () => {
	const [exams, setExams] = useState([]);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState("");
	const navigate = useNavigate();

	useEffect(() => {
		const fetchExams = async () => {
			setLoading(true);
			setError("");
			try {
				const res = await axiosInstance.get("/exams/");
				setExams(res.data);
			} catch (err) {
				setError(err.response?.data?.detail || "Failed to fetch exams");
			} finally {
				setLoading(false);
			}
		};
		fetchExams();
	}, []);

	return (
		<div className="max-w-6xl mx-auto py-10 px-4">
			<div className="flex items-center justify-between mb-8">
				<h1 className="text-3xl font-bold">Your Exams</h1>
				<button
					className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
					onClick={() => navigate("/exams/create")}
				>
					Create New Exam
				</button>
			</div>
			{loading ? (
				<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
					{[...Array(3)].map((_, i) => (
						<div key={i} className="bg-white p-6 rounded shadow animate-pulse h-48" />
					))}
				</div>
			) : error ? (
				<div className="text-red-600 text-center py-8">{error}</div>
			) : exams.length === 0 ? (
				<div className="text-gray-500 text-center py-8">No exams yet. Create your first exam.</div>
			) : (
				<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
					{exams.map((exam) => (
						<ExamCard key={exam.id} exam={exam} />
					))}
				</div>
			)}
		</div>
	);
};

export default DashboardPage;
