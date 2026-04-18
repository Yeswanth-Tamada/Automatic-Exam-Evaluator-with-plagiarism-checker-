import React from "react";
import { useNavigate } from "react-router-dom";

const formatDate = (dateStr) => {
	const d = new Date(dateStr);
	return d.toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
};

const ExamCard = ({ exam }) => {
	const navigate = useNavigate();
	return (
		<div className="bg-white rounded shadow p-6 hover:shadow-lg transition cursor-pointer flex flex-col justify-between h-full">
			<div>
				<div className="flex items-center justify-between mb-2">
					<h2 className="text-xl font-bold text-gray-900">{exam.title}</h2>
					<span className="bg-blue-100 text-blue-800 text-xs font-semibold px-2 py-1 rounded">{exam.total_marks} marks</span>
				</div>
				<div className="text-gray-500 text-sm mb-2">{exam.subject}</div>
				<div className="flex items-center space-x-2 mb-2">
					<span className={`px-2 py-0.5 rounded text-xs font-semibold ${exam.status === "active" ? "bg-green-100 text-green-700" : "bg-gray-200 text-gray-600"}`}>
						{exam.status === "active" ? "Active" : "Closed"}
					</span>
					<span className="text-xs text-gray-400">{exam.questions?.length || 0} questions</span>
				</div>
				<div className="text-xs text-gray-400 mb-4">Created: {formatDate(exam.created_at)}</div>
			</div>
			<div className="flex space-x-2 mt-auto">
				<button
					className="flex-1 bg-indigo-600 text-white py-1.5 rounded hover:bg-indigo-700 text-sm"
					onClick={() => navigate(`/exams/${exam.id}/upload`)}
				>
					Upload Papers
				</button>
				<button
					className="flex-1 bg-gray-200 text-gray-800 py-1.5 rounded hover:bg-gray-300 text-sm"
					onClick={() => navigate(`/exams/${exam.id}/results`)}
				>
					View Results
				</button>
			</div>
		</div>
	);
};

export default ExamCard;
