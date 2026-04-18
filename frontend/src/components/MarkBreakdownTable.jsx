import React from "react";

const getCellColor = (percentage) => {
	if (percentage >= 70) return "bg-green-50";
	if (percentage >= 50) return "bg-yellow-50";
	return "bg-red-50";
};

const MarkBreakdownTable = ({ questions, studentResults }) => {
	return (
		<div className="overflow-x-auto">
			<table className="min-w-full border rounded shadow text-sm">
				<thead className="bg-gray-100 sticky top-0 z-10">
					<tr>
						<th className="px-3 py-2 border-b">Roll No</th>
						<th className="px-3 py-2 border-b">Name</th>
						{questions.map((q, idx) => (
							<th key={idx} className="px-3 py-2 border-b">Q{q.question_number}</th>
						))}
						<th className="px-3 py-2 border-b">Total</th>
						<th className="px-3 py-2 border-b">%</th>
					</tr>
				</thead>
				<tbody>
					{studentResults.map((res, idx) => {
						const percent = Math.round(res.percentage);
						return (
							<tr key={idx} className={idx % 2 === 0 ? "bg-white" : "bg-gray-50"}>
								<td className="px-3 py-2 border-b">{res.roll_number}</td>
								<td className="px-3 py-2 border-b">{res.full_name}</td>
								{questions.map((q, qidx) => {
									const ev = res.evaluation_results.find(e => e.question_number === q.question_number);
									return (
										<td key={qidx} className="px-3 py-2 border-b text-center">
											{ev ? `${ev.marks_awarded} / ${ev.max_marks}` : "-"}
										</td>
									);
								})}
								<td className="px-3 py-2 border-b font-semibold text-center">{res.total_marks_awarded}</td>
								<td className={`px-3 py-2 border-b font-semibold text-center ${getCellColor(percent)}`}>{percent}%</td>
							</tr>
						);
					})}
				</tbody>
			</table>
		</div>
	);
};

export default MarkBreakdownTable;
