import React, { useEffect, useState, useRef } from "react";
import { useParams, useNavigate } from "react-router-dom";
import axiosInstance from "../api/axiosInstance";

const statusSteps = [
	"pending",
	"ocr_done",
	"structured",
	"evaluated",
	"completed",
	"failed",
];

const statusLabels = {
	pending: "Pending",
	ocr_done: "OCR Done",
	structured: "Structured",
	evaluated: "Evaluated",
	completed: "Completed",
	failed: "Failed",
	ocr_processing: "OCR Processing",
	structuring: "Structuring",
	evaluating: "Evaluating",
};

const UploadPage = () => {
	const { examId } = useParams();
	const navigate = useNavigate();
	const [exam, setExam] = useState(null);
	const [students, setStudents] = useState([]);
	const [submissions, setSubmissions] = useState([]);
	const [selectedStudent, setSelectedStudent] = useState("");
	const [file, setFile] = useState(null);
	const [uploading, setUploading] = useState(false);
	const [error, setError] = useState("");
	const [addStudent, setAddStudent] = useState({ roll_number: "", full_name: "" });
	const [addingStudent, setAddingStudent] = useState(false);
	const [addStudentError, setAddStudentError] = useState("");
	const pollingRefs = useRef({});

	// Fetch exam info and students
	useEffect(() => {
		const fetchData = async () => {
			try {
				const [examRes, studentsRes] = await Promise.all([
					axiosInstance.get(`/exams/${examId}`),
					axiosInstance.get(`/exams/${examId}/students`),
				]);
				setExam(examRes.data);
				setStudents(studentsRes.data);
			} catch (err) {
				setError("Failed to load exam or students");
			}
		};
		fetchData();
	}, [examId]);

	// Fetch all submissions
	const fetchSubmissions = async () => {
		try {
			const res = await axiosInstance.get(`/exams/${examId}/submissions/`);
			setSubmissions(res.data);
		} catch (err) {
			// ignore
		}
	};
	useEffect(() => { fetchSubmissions(); }, [examId]);

	// Poll submission status
	useEffect(() => {
		submissions.forEach((sub) => {
			if (sub.status && ["completed", "failed"].includes(sub.status)) {
				if (pollingRefs.current[sub.id]) {
					clearInterval(pollingRefs.current[sub.id]);
					delete pollingRefs.current[sub.id];
				}
				return;
			}
			if (!pollingRefs.current[sub.id]) {
				pollingRefs.current[sub.id] = setInterval(async () => {
					try {
						const res = await axiosInstance.get(`/exams/${examId}/submissions/${sub.id}`);
						setSubmissions((prev) => prev.map((s) => (s.id === sub.id ? res.data : s)));
						if (["completed", "failed"].includes(res.data.status)) {
							clearInterval(pollingRefs.current[sub.id]);
							delete pollingRefs.current[sub.id];
						}
					} catch {}
				}, 5000);
			}
		});
		return () => {
			Object.values(pollingRefs.current).forEach(clearInterval);
			pollingRefs.current = {};
		};
	}, [submissions, examId]);

	// Handle file upload
	const handleUpload = async (e) => {
		e.preventDefault();
		setError("");
		if (!selectedStudent || !file) {
			setError("Select a student and file");
			return;
		}
		setUploading(true);
		try {
			const formData = new FormData();
			formData.append("file", file);
			await axiosInstance.post(
				`/exams/${examId}/submissions/${selectedStudent}/upload`,
				formData,
				{ headers: { "Content-Type": "multipart/form-data" } }
			);
			setFile(null);
			setSelectedStudent("");
			fetchSubmissions();
		} catch (err) {
			setError(err.response?.data?.detail || "Upload failed");
		} finally {
			setUploading(false);
		}
	};

	// Add new student
	const handleAddStudent = async (e) => {
		e.preventDefault();
		setAddStudentError("");
		setAddingStudent(true);
		try {
			await axiosInstance.post(`/exams/${examId}/students`, addStudent);
			setAddStudent({ roll_number: "", full_name: "" });
			const res = await axiosInstance.get(`/exams/${examId}/students`);
			setStudents(res.data);
		} catch (err) {
			setAddStudentError(err.response?.data?.detail || "Failed to add student");
		} finally {
			setAddingStudent(false);
		}
	};

	// Status tracker for a student
	const renderStatusTracker = (status) => {
		const idx = statusSteps.indexOf(status);
		return (
			<div className="flex items-center space-x-2">
				{statusSteps.slice(0, -1).map((step, i) => (
					<div key={step} className="flex items-center">
						<span className={`w-5 h-5 flex items-center justify-center rounded-full text-xs font-bold border-2 ${i < idx ? "bg-green-500 text-white border-green-500" : i === idx ? "bg-blue-500 text-white border-blue-500" : "bg-gray-200 text-gray-400 border-gray-300"}`}>
							{i < idx ? "✓" : i === idx ? i + 1 : i + 1}
						</span>
						{i < statusSteps.length - 2 && <span className="w-6 h-1 bg-gray-300 mx-1 rounded" />}
					</div>
				))}
				<span className={`ml-2 text-xs font-semibold ${status === "completed" ? "text-green-600" : status === "failed" ? "text-red-600" : "text-gray-500"}`}>
					{statusLabels[status] || status}
				</span>
			</div>
		);
	};

	return (
		<div className="max-w-6xl mx-auto py-10 px-4">
			<h1 className="text-2xl font-bold mb-6">{exam ? exam.title : "Loading..."}</h1>
			<div className="grid grid-cols-1 md:grid-cols-2 gap-8">
				{/* LEFT: Student list and status */}
				<div>
					<div className="mb-4 flex items-center justify-between">
						<h2 className="font-semibold text-lg">Students</h2>
						<form className="flex space-x-2" onSubmit={handleAddStudent}>
							<input
								type="text"
								placeholder="Roll No"
								className="border px-2 py-1 rounded text-sm"
								value={addStudent.roll_number}
								onChange={e => setAddStudent(s => ({ ...s, roll_number: e.target.value }))}
								required
							/>
							<input
								type="text"
								placeholder="Full Name"
								className="border px-2 py-1 rounded text-sm"
								value={addStudent.full_name}
								onChange={e => setAddStudent(s => ({ ...s, full_name: e.target.value }))}
								required
							/>
							<button
								type="submit"
								className="bg-green-600 text-white px-3 py-1 rounded text-sm"
								disabled={addingStudent}
							>
								{addingStudent ? "Adding..." : "Add"}
							</button>
						</form>
					</div>
					{addStudentError && <div className="text-red-600 text-xs mb-2">{addStudentError}</div>}
					<ul className="space-y-3">
						{students.map((stu) => {
							const sub = submissions.find(s => s.student_id === stu.id);
							return (
								<li key={stu.id} className="bg-gray-50 p-3 rounded flex items-center justify-between">
									<div>
										<div className="font-medium">{stu.full_name} <span className="text-xs text-gray-400 ml-2">({stu.roll_number})</span></div>
										{sub ? renderStatusTracker(sub.status) : <span className="text-xs text-gray-400">No upload</span>}
									</div>
									{sub && ["evaluated", "completed"].includes(sub.status) && (
										<button
											className="ml-2 text-blue-600 hover:underline text-xs"
											onClick={() => navigate(`/exams/${examId}/results?student=${stu.id}`)}
										>View Results</button>
									)}
									{sub && sub.status === "failed" && (
										<span className="ml-2 text-red-600 text-xs font-semibold">Failed</span>
									)}
								</li>
							);
						})}
					</ul>
				</div>
				{/* RIGHT: Upload form */}
				<div>
					<h2 className="font-semibold text-lg mb-2">Upload Answer Sheet</h2>
					<form onSubmit={handleUpload} className="space-y-4 bg-gray-50 p-4 rounded shadow">
						<div>
							<label className="block text-gray-700 mb-1">Select Student</label>
							<select
								className="w-full border px-3 py-2 rounded"
								value={selectedStudent}
								onChange={e => setSelectedStudent(e.target.value)}
								required
							>
								<option value="">-- Select --</option>
								{students.map(stu => (
									<option key={stu.id} value={stu.id}>{stu.full_name} ({stu.roll_number})</option>
								))}
							</select>
						</div>
						<div>
							<label className="block text-gray-700 mb-1">Select File</label>
							<input
								type="file"
								accept=".pdf,.jpg,.jpeg,.png"
								className="w-full border px-3 py-2 rounded"
								onChange={e => setFile(e.target.files[0])}
								required
							/>
						</div>
						{error && <div className="text-red-600 text-xs">{error}</div>}
						<button
							type="submit"
							className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700"
							disabled={uploading}
						>
							{uploading ? "Uploading..." : "Upload Answer Sheet"}
						</button>
					</form>
				</div>
			</div>
			{/* Uploaded submissions table */}
			<div className="mt-10">
				<h2 className="font-semibold text-lg mb-2">Uploaded Submissions</h2>
				<div className="overflow-x-auto">
					<table className="min-w-full border rounded shadow text-sm">
						<thead className="bg-gray-100">
							<tr>
								<th className="px-3 py-2 border-b">Student Name</th>
								<th className="px-3 py-2 border-b">Roll No</th>
								<th className="px-3 py-2 border-b">File</th>
								<th className="px-3 py-2 border-b">Status</th>
								<th className="px-3 py-2 border-b">Uploaded At</th>
							</tr>
						</thead>
						<tbody>
							{submissions.map((sub, idx) => {
								const stu = students.find(s => s.id === sub.student_id);
								return (
									<tr key={sub.id} className={idx % 2 === 0 ? "bg-white" : "bg-gray-50"}>
										<td className="px-3 py-2 border-b">{stu ? stu.full_name : "-"}</td>
										<td className="px-3 py-2 border-b">{stu ? stu.roll_number : "-"}</td>
										<td className="px-3 py-2 border-b">{sub.file_name}</td>
										<td className="px-3 py-2 border-b">{statusLabels[sub.status] || sub.status}</td>
										<td className="px-3 py-2 border-b">{sub.uploaded_at ? new Date(sub.uploaded_at).toLocaleString() : "-"}</td>
									</tr>
								);
							})}
						</tbody>
					</table>
				</div>
			</div>
		</div>
	);
};

export default UploadPage;
