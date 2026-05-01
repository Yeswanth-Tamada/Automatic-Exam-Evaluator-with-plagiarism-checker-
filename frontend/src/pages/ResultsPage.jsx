import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import axiosInstance from "../api/axiosInstance";
import StudentResultCard from "../components/StudentResultCard";
import PlagiarismBadge from "../components/PlagiarismBadge";
import MarkBreakdownTable from "../components/MarkBreakdownTable";

const percentColor = (pct) => pct >= 70 ? "text-green-700" : pct >= 50 ? "text-yellow-700" : "text-red-700";
const clampPercent = (value) => Math.max(0, Math.min(100, Number.isFinite(value) ? value : 0));

const EmptyChart = ({ message }) => (
	<div className="h-52 flex items-center justify-center text-sm text-gray-400">
		{message}
	</div>
);

const ChartCard = ({ title, subtitle, children }) => (
	<section className="bg-white border border-gray-200 rounded-lg shadow-sm p-4">
		<div className="mb-4">
			<h2 className="font-semibold text-gray-900">{title}</h2>
			{subtitle && <p className="text-xs text-gray-500 mt-1">{subtitle}</p>}
		</div>
		{children}
	</section>
);

const HorizontalBarChart = ({ data, valueSuffix = "", emptyMessage }) => {
	if (!data.length) return <EmptyChart message={emptyMessage} />;

	return (
		<div className="space-y-3 max-h-72 overflow-y-auto pr-1">
			{data.map((item) => {
				const width = clampPercent(item.value);
				return (
					<div key={item.label} className="grid grid-cols-[minmax(7rem,1fr)_minmax(9rem,2fr)_3.5rem] gap-3 items-center text-sm">
						<div className="truncate text-gray-700" title={item.label}>{item.label}</div>
						<div className="h-3 bg-gray-100 rounded-full overflow-hidden">
							<div className="h-full bg-blue-600 rounded-full" style={{ width: `${width}%` }} />
						</div>
						<div className="text-right font-semibold text-gray-800">{item.displayValue ?? `${Math.round(item.value)}${valueSuffix}`}</div>
					</div>
				);
			})}
		</div>
	);
};

const VerticalBarChart = ({ data, emptyMessage }) => {
	const maxValue = Math.max(...data.map((item) => item.value), 0);
	if (!data.length || maxValue === 0) return <EmptyChart message={emptyMessage} />;

	return (
		<div className="h-56 flex items-end gap-3 border-b border-l border-gray-200 px-3 pt-4">
			{data.map((item) => {
				const height = maxValue ? (item.value / maxValue) * 100 : 0;
				return (
					<div key={item.label} className="flex-1 min-w-0 flex flex-col items-center justify-end gap-2">
						<div className="text-xs font-semibold text-gray-700">{item.value}</div>
						<div className="w-full max-w-14 bg-emerald-500 rounded-t" style={{ height: `${Math.max(height, 6)}%` }} />
						<div className="text-[11px] text-gray-500 text-center leading-tight h-8 flex items-start">{item.label}</div>
					</div>
				);
			})}
		</div>
	);
};

const DonutChart = ({ data, emptyMessage }) => {
	const total = data.reduce((sum, item) => sum + item.value, 0);
	if (total === 0) return <EmptyChart message={emptyMessage} />;

	let cumulative = 0;
	const background = data
		.filter((item) => item.value > 0)
		.map((item) => {
			const start = (cumulative / total) * 100;
			cumulative += item.value;
			const end = (cumulative / total) * 100;
			return `${item.color} ${start}% ${end}%`;
		})
		.join(", ");

	return (
		<div className="flex flex-col sm:flex-row items-center gap-6">
			<div
				className="w-36 h-36 rounded-full relative shrink-0"
				style={{ background: `conic-gradient(${background})` }}
				aria-label="Plagiarism risk donut chart"
			>
				<div className="absolute inset-8 bg-white rounded-full flex items-center justify-center">
					<div className="text-center">
						<div className="text-2xl font-bold text-gray-900">{total}</div>
						<div className="text-xs text-gray-500">alerts</div>
					</div>
				</div>
			</div>
			<div className="space-y-2 w-full">
				{data.map((item) => (
					<div key={item.label} className="flex items-center justify-between text-sm">
						<span className="flex items-center gap-2 text-gray-700">
							<span className="w-3 h-3 rounded-sm" style={{ backgroundColor: item.color }} />
							{item.label}
						</span>
						<span className="font-semibold text-gray-900">{item.value}</span>
					</div>
				))}
			</div>
		</div>
	);
};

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
	const studentPerformanceData = summary.student_results.map((res) => ({
		label: `${res.roll_number} - ${res.full_name}`,
		value: clampPercent(res.percentage),
	}));
	const questionAverageData = summary.questions.map((question) => {
		const marks = summary.student_results
			.map((res) => res.evaluation_results.find((ev) => ev.question_number === question.question_number))
			.filter(Boolean);
		const averageMarks = marks.length
			? marks.reduce((sum, ev) => sum + Number(ev.marks_awarded || 0), 0) / marks.length
			: 0;
		const percentage = question.max_marks ? (averageMarks / question.max_marks) * 100 : 0;
		return {
			label: `Q${question.question_number}`,
			value: clampPercent(percentage),
			displayValue: `${averageMarks.toFixed(1)} / ${question.max_marks}`,
		};
	});
	const marksDistributionData = [
		{ label: "0-39%", min: 0, max: 39 },
		{ label: "40-59%", min: 40, max: 59 },
		{ label: "60-79%", min: 60, max: 79 },
		{ label: "80-100%", min: 80, max: 100 },
	].map((bucket) => ({
		label: bucket.label,
		value: summary.student_results.filter((res) => {
			const percentage = clampPercent(res.percentage);
			return percentage >= bucket.min && percentage <= bucket.max;
		}).length,
	}));
	const plagiarismRiskData = [
		{ label: "High", value: summary.plagiarism_reports?.filter((r) => r.risk_level === "HIGH").length || 0, color: "#dc2626" },
		{ label: "Medium", value: summary.plagiarism_reports?.filter((r) => r.risk_level === "MEDIUM").length || 0, color: "#d97706" },
		{ label: "Low", value: summary.plagiarism_reports?.filter((r) => r.risk_level === "LOW").length || 0, color: "#6b7280" },
	];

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

			{/* SECTION 2: Graphs */}
			<div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-10">
				<ChartCard title="Student Performance" subtitle="Percentage scored by each student">
					<HorizontalBarChart
						data={studentPerformanceData}
						valueSuffix="%"
						emptyMessage="No student results available."
					/>
				</ChartCard>
				<ChartCard title="Question-wise Average" subtitle="Average marks for each question">
					<HorizontalBarChart
						data={questionAverageData}
						emptyMessage="No question results available."
					/>
				</ChartCard>
				<ChartCard title="Marks Distribution" subtitle="Number of students in each score range">
					<VerticalBarChart
						data={marksDistributionData}
						emptyMessage="No marks distribution available."
					/>
				</ChartCard>
				<ChartCard title="Plagiarism Risk" subtitle="Alert count by risk level">
					<DonutChart
						data={plagiarismRiskData}
						emptyMessage="No plagiarism alerts available."
					/>
				</ChartCard>
			</div>

			{/* SECTION 3: Student Results Table */}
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

			{/* SECTION 4: Plagiarism Report */}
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
