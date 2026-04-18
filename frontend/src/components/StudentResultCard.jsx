import React from "react";

const ProgressBar = ({ value, max }) => (
	<div className="w-full bg-gray-200 rounded h-3 mb-1">
		<div
			className="bg-blue-600 h-3 rounded"
			style={{ width: `${Math.round((value / max) * 100)}%` }}
		></div>
	</div>
);

const StudentResultCard = ({ result }) => {
	return (
		<div className="bg-white rounded shadow p-6 mb-4">
			<div className="flex items-center justify-between mb-2">
				<div className="font-bold text-lg">{result.full_name} <span className="text-gray-500 text-sm">({result.roll_number})</span></div>
				<div className="font-semibold text-blue-700">{result.total_marks_awarded} / {result.total_max_marks} marks</div>
			</div>
			<div className="space-y-4">
				{result.evaluation_results.map((ev, idx) => (
					<div key={idx} className="border-b pb-3">
						<div className="flex items-center justify-between mb-1">
							<div className="font-medium">Q{ev.question_number}</div>
							<div className="text-sm font-semibold">{ev.marks_awarded} / {ev.max_marks} marks</div>
						</div>
						<ProgressBar value={ev.marks_awarded} max={ev.max_marks} />
						<div className="flex flex-wrap items-center gap-2 mt-1">
							{ev.matched_points && ev.matched_points.map((pt, i) => (
								<span key={i} className="inline-flex items-center text-green-700 text-xs bg-green-100 px-2 py-0.5 rounded"><span className="mr-1">✔</span>{pt}</span>
							))}
							{ev.missing_points && ev.missing_points.map((pt, i) => (
								<span key={i} className="inline-flex items-center text-red-700 text-xs bg-red-100 px-2 py-0.5 rounded"><span className="mr-1">✗</span>{pt}</span>
							))}
						</div>
						{ev.reason && (
							<div className="italic text-gray-500 text-xs mt-1">{ev.reason}</div>
						)}
					</div>
				))}
			</div>
		</div>
	);
};

export default StudentResultCard;
