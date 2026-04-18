import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import axiosInstance from "../api/axiosInstance";
import StudentResultCard from "../components/StudentResultCard";
import PlagiarismBadge from "../components/PlagiarismBadge";
import MarkBreakdownTable from "../components/MarkBreakdownTable";

const percentColor = (pct) => pct >= 70 ? "text-green-700" : pct >= 50 ? "text-yellow-700" : "text-red-700";

const ResultsPage = () => {
	const { examId } = useParams();
	const [summary, setSummary] = useState(null);
	const [loading, setLoading] = useState(true);
	const [error, setError] = useState("");
	const [expanded, setExpanded] = useState(null);
	const [plagFilter, setPlagFilter] = useState("ALL");

	useEffect(() => {
		const fetchResults = async () => {
			setLoading(true);
			setError("");
			try {
				const res = await axiosInstance.get(`/results/exam/${examId}`);
				setSummary(res.data);
			} catch (err) {
				setError("Failed to load results");
			} finally {
				setLoading(false);
			}
		};
		fetchResults();
	}, [examId]);

	const handleExport = async () => {
		try {
			const res = await axiosInstance.get(`/results/exam/${examId}/export`, { responseType: "blob" });
			const url = window.URL.createObjectURL(new Blob([res.data]));
			const link = document.createElement("a");
			link.href = url;
			link.setAttribute("download", `exam_${examId}_results.csv`);
			document.body.appendChild(link);
			link.click();
			link.remove();
		} catch {}
	};

	if (loading) return <div className="text-center py-20">Loading...</div>;
	if (error) return <div className="text-red-600 text-center py-20">{error}</div>;
	if (!summary) return null;

	// Plagiarism filter
	const filteredPlag = summary.plagiarism_reports?.filter((r) => {
		if (plagFilter === "ALL") return true;
		return r.risk_level === plagFilter;
	}) || [];

	return (
		<div className="max-w-7xl mx-auto py-10 px-4">
			{/* SECTION 1: Summary Header */}
			<div className="flex flex-col md:flex-row md:items-center md:justify-between mb-8">
				<div>
					<h1 className="text-2xl font-bold mb-2">{summary.exam_title}</h1>
					<div className="flex space-x-6 text-gray-700">
						<span>Total students: <b>{summary.total_students}</b></span>
					<span>Completed: <b>{summary.completed_students}</b></span>
						<span>Average: <b>{summary.average_percentage}%</b></span>
					</div>
				</div>
				<button
					className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 mt-4 md:mt-0"
					onClick={handleExport}
				>Export CSV</button>
			</div>

			{/* SECTION 2: Student Results Table */}
			<div className="mb-10">
				<h2 className="font-semibold text-lg mb-2">Student Results</h2>
				<div className="overflow-x-auto">
					<table className="min-w-full border rounded shadow text-sm">
						<thead className="bg-gray-100">
							<tr>
								<th className="px-3 py-2 border-b">Rank</th>
								<th className="px-3 py-2 border-b">Roll No</th>
								<th className="px-3 py-2 border-b">Name</th>
								{summary.questions.map((q, idx) => (
									<th key={idx} className="px-3 py-2 border-b">Q{q.question_number}</th>
								))}
								<th className="px-3 py-2 border-b">Total</th>
								<th className="px-3 py-2 border-b">%</th>
							</tr>
						</thead>
						<tbody>
							{summary.student_results.map((res, idx) => {
							const percent = Math.round(res.percentage);
							return (
								<React.Fragment key={res.student_id}>
									<tr
										className={`cursor-pointer ${expanded === res.student_id ? "bg-blue-50" : idx % 2 === 0 ? "bg-white" : "bg-gray-50"}`}
										onClick={() => setExpanded(expanded === res.student_id ? null : res.student_id)}
									>
										<td className="px-3 py-2 border-b text-center">{idx + 1}</td>
											<td className="px-3 py-2 border-b">{res.roll_number}</td>
											<td className="px-3 py-2 border-b">{res.full_name}</td>
											{summary.questions.map((q, qidx) => {
												const ev = res.evaluation_results.find(e => e.question_number === q.question_number);
												return (
													<td key={qidx} className="px-3 py-2 border-b text-center">{ev ? `${ev.marks_awarded} / ${ev.max_marks}` : "-"}</td>
												);
											})}
											<td className="px-3 py-2 border-b font-semibold text-center">{res.total_marks_awarded}</td>
											<td className={`px-3 py-2 border-b font-semibold text-center ${percentColor(percent)}`}>{percent}%</td>
										</tr>
										{expanded === res.student_id && (
											<tr>
												<td colSpan={4 + summary.questions.length} className="p-0">
													<StudentResultCard result={res} />
												</td>
											</tr>
										)}
									</React.Fragment>
								);
							})}
						</tbody>
					</table>
				</div>
			</div>

			{/* SECTION 3: Plagiarism Report */}
			<div>
				<h2 className="font-semibold text-lg mb-2">Plagiarism Alerts</h2>
				<div className="mb-2 flex space-x-2">
					{['ALL', 'HIGH', 'MEDIUM'].map(lvl => (
						<button
							key={lvl}
							className={`px-3 py-1 rounded text-xs font-semibold border ${plagFilter === lvl ? "bg-blue-600 text-white border-blue-600" : "bg-gray-100 border-gray-300 text-gray-700"}`}
							onClick={() => setPlagFilter(lvl)}
						>{lvl === 'ALL' ? 'All' : lvl.charAt(0) + lvl.slice(1).toLowerCase()}</button>
					))}
				</div>
				<div className="overflow-x-auto">
					<table className="min-w-full border rounded shadow text-sm">
						<thead className="bg-gray-100">
							<tr>
								<th className="px-3 py-2 border-b">Question</th>
								<th className="px-3 py-2 border-b">Student A</th>
								<th className="px-3 py-2 border-b">Student B</th>
								<th className="px-3 py-2 border-b">Risk Score</th>
								<th className="px-3 py-2 border-b">Risk Level</th>
							</tr>
						</thead>
						<tbody>
							{filteredPlag.length === 0 ? (
								<tr><td colSpan={5} className="text-center text-gray-400 py-4">No plagiarism alerts.</td></tr>
							) : filteredPlag.map((r, idx) => (
								<tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-gray-50"}>
									<td className="px-3 py-2 border-b">Q{r.question_number}</td>
									<td className="px-3 py-2 border-b">{r.student_a_name}</td>
									<td className="px-3 py-2 border-b">{r.student_b_name}</td>
									<td className="px-3 py-2 border-b text-center">{r.risk_score}</td>
									<td className="px-3 py-2 border-b text-center"><PlagiarismBadge riskLevel={r.risk_level} /></td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			</div>
		</div>
	);
};

export default ResultsPage;
