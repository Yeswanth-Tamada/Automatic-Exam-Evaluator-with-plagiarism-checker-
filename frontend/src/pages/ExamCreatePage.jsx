import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import axiosInstance from "../api/axiosInstance";

const ExamCreatePage = () => {
	const [step, setStep] = useState(1);
	const [title, setTitle] = useState("");
	const [subject, setSubject] = useState("");
	const [totalMarks, setTotalMarks] = useState("");
	const [questions, setQuestions] = useState([]);
	const [questionText, setQuestionText] = useState("");
	const [modelAnswer, setModelAnswer] = useState("");
	const [keyPoints, setKeyPoints] = useState([""]);
	const [maxMarks, setMaxMarks] = useState("");
	const [loading, setLoading] = useState(false);
	const [error, setError] = useState("");
	const [success, setSuccess] = useState(false);
	const navigate = useNavigate();

	// Add a new question to the list
	const handleAddQuestion = () => {
		if (!questionText.trim() || !maxMarks) return;
		setQuestions([
			...questions,
			{
				question_number: questions.length + 1,
				question_text: questionText,
				model_answer: modelAnswer,
				key_points: keyPoints.filter((kp) => kp.trim()),
				max_marks: Number(maxMarks),
			},
		]);
		setQuestionText("");
		setModelAnswer("");
		setKeyPoints([""]);
		setMaxMarks("");
	};

	// Remove a question by index
	const handleRemoveQuestion = (idx) => {
		setQuestions(questions.filter((_, i) => i !== idx));
	};

	// Add/remove key point fields
	const handleAddKeyPoint = () => setKeyPoints([...keyPoints, ""]);
	const handleRemoveKeyPoint = (idx) => setKeyPoints(keyPoints.filter((_, i) => i !== idx));

	// Submit exam
	const handleSubmit = async () => {
		setLoading(true);
		setError("");
		try {
			await axiosInstance.post("/exams/", {
				title,
				subject,
				total_marks: Number(totalMarks),
				questions,
			});
			setSuccess(true);
			setTimeout(() => navigate("/"), 1200);
		} catch (err) {
			setError(err.response?.data?.detail || "Failed to create exam");
		} finally {
			setLoading(false);
		}
	};

	return (
		<div className="max-w-4xl mx-auto py-10 px-4">
			<div className="mb-8 flex items-center space-x-4">
				<div className={`font-semibold ${step === 1 ? "text-blue-600" : "text-gray-400"}`}>Step 1: Exam Details</div>
				<div className="h-1 w-8 bg-gray-300 rounded" />
				<div className={`font-semibold ${step === 2 ? "text-blue-600" : "text-gray-400"}`}>Step 2: Add Questions</div>
			</div>
			<div className="bg-white rounded shadow p-8">
				{step === 1 && (
					<div className="grid grid-cols-1 md:grid-cols-2 gap-6">
						<div>
							<label className="block text-gray-700 mb-1">Title</label>
							<input
								type="text"
								className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
								value={title}
								onChange={(e) => setTitle(e.target.value)}
								required
							/>
						</div>
						<div>
							<label className="block text-gray-700 mb-1">Subject</label>
							<input
								type="text"
								className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
								value={subject}
								onChange={(e) => setSubject(e.target.value)}
								required
							/>
						</div>
						<div>
							<label className="block text-gray-700 mb-1">Total Marks</label>
							<input
								type="number"
								className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
								value={totalMarks}
								onChange={(e) => setTotalMarks(e.target.value)}
								min={1}
								required
							/>
						</div>
						<div className="flex items-end">
							<button
								className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 mt-4"
								onClick={() => setStep(2)}
								disabled={!title.trim() || !subject.trim() || !totalMarks}
							>
								Next
							</button>
						</div>
					</div>
				)}
				{step === 2 && (
					<div className="grid grid-cols-1 md:grid-cols-2 gap-8">
						{/* Left: List of added questions */}
						<div>
							<h3 className="font-semibold mb-2">Questions</h3>
							{questions.length === 0 ? (
								<div className="text-gray-400">No questions added yet.</div>
							) : (
								<ul className="space-y-3">
									{questions.map((q, idx) => (
										<li key={idx} className="bg-gray-50 p-3 rounded flex justify-between items-center">
											<div>
												<div className="font-medium">Q{q.question_number}: {q.question_text.slice(0, 40)}{q.question_text.length > 40 ? "..." : ""}</div>
												<div className="text-xs text-gray-500">Max Marks: {q.max_marks}</div>
											</div>
											<button
												className="text-red-500 hover:underline text-sm"
												onClick={() => handleRemoveQuestion(idx)}
											>Remove</button>
										</li>
									))}
								</ul>
							)}
						</div>
						{/* Right: Add question form */}
						<div>
							<h3 className="font-semibold mb-2">Add Question</h3>
							<div className="mb-2">
								<label className="block text-gray-700 mb-1">Question Number</label>
								<input
									type="number"
									className="w-full border px-3 py-2 rounded bg-gray-100"
									value={questions.length + 1}
									readOnly
								/>
							</div>
							<div className="mb-2">
								<label className="block text-gray-700 mb-1">Question Text</label>
								<textarea
									className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
									value={questionText}
									onChange={(e) => setQuestionText(e.target.value)}
									rows={2}
									required
								/>
							</div>
							<div className="mb-2">
								<label className="block text-gray-700 mb-1">Model Answer</label>
								<textarea
									className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
									value={modelAnswer}
									onChange={(e) => setModelAnswer(e.target.value)}
									rows={2}
								/>
							</div>
							<div className="mb-2">
								<label className="block text-gray-700 mb-1">Key Points</label>
								{keyPoints.map((kp, idx) => (
									<div key={idx} className="flex items-center mb-1">
										<input
											type="text"
											className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
											value={kp}
											onChange={(e) => setKeyPoints(keyPoints.map((v, i) => i === idx ? e.target.value : v))}
										/>
										{keyPoints.length > 1 && (
											<button
												className="ml-2 text-red-500 hover:underline"
												onClick={() => handleRemoveKeyPoint(idx)}
												type="button"
											>Remove</button>
										)}
									</div>
								))}
								<button
									className="mt-1 text-blue-600 hover:underline text-sm"
									onClick={handleAddKeyPoint}
									type="button"
								>+ Add Key Point</button>
							</div>
							<div className="mb-2">
								<label className="block text-gray-700 mb-1">Max Marks</label>
								<input
									type="number"
									className="w-full border px-3 py-2 rounded focus:outline-none focus:ring"
									value={maxMarks}
									onChange={(e) => setMaxMarks(e.target.value)}
									min={1}
									required
								/>
							</div>
							<button
								className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700 mt-2"
								onClick={handleAddQuestion}
								type="button"
								disabled={!questionText.trim() || !maxMarks}
							>
								Add Question
							</button>
						</div>
					</div>
				)}
				{/* Footer: Back/Submit */}
				{step === 2 && (
					<div className="flex justify-between mt-8">
						<button
							className="bg-gray-200 text-gray-800 px-6 py-2 rounded hover:bg-gray-300"
							onClick={() => setStep(1)}
							disabled={loading}
						>
							Back
						</button>
						<button
							className="bg-blue-600 text-white px-6 py-2 rounded hover:bg-blue-700 flex items-center"
							onClick={handleSubmit}
							disabled={loading || questions.length === 0}
						>
							{loading && (
								<span className="animate-spin h-5 w-5 mr-2 border-b-2 border-white rounded-full inline-block"></span>
							)}
							Submit Exam
						</button>
					</div>
				)}
				{error && <div className="text-red-600 text-center mt-4">{error}</div>}
				{success && <div className="text-green-600 text-center mt-4">Exam created successfully!</div>}
			</div>
		</div>
	);
};

export default ExamCreatePage;
