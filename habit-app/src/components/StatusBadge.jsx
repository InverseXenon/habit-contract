/** StatusBadge — color-coded contract status */
export default function StatusBadge({ status }) {
    const classes = {
        DRAFT: "badge badge-draft",
        ACTIVE: "badge badge-active",
        COMPLETED: "badge badge-completed",
        FAILED: "badge badge-failed",
        CANCELLED: "badge badge-cancelled",
    };
    const icons = {
        DRAFT: "✨", ACTIVE: "⚡", COMPLETED: "🏆", FAILED: "💀", CANCELLED: "🌑",
    };
    return (
        <span className={`${classes[status] || "badge"} animate-float`}>
            {icons[status] || "•"} {status}
        </span>
    );
}
