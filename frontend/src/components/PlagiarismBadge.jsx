import React from "react";

const badgeStyles = {
	HIGH: "bg-red-100 text-red-700 border border-red-400",
	MEDIUM: "bg-yellow-100 text-yellow-800 border border-yellow-400",
	LOW: "bg-gray-200 text-gray-700 border border-gray-300",
};

const PlagiarismBadge = ({ riskLevel }) => {
	let label, icon;
	if (riskLevel === "HIGH") {
		label = "⚠ HIGH";
		icon = null;
	} else if (riskLevel === "MEDIUM") {
		label = "! MEDIUM";
		icon = null;
	} else {
		label = "LOW";
		icon = null;
	}
	return (
		<span className={`inline-block px-2 py-0.5 rounded text-xs font-semibold ${badgeStyles[riskLevel] || badgeStyles.LOW}`}>
			{label}
		</span>
	);
};

export default PlagiarismBadge;
