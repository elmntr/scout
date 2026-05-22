const StatsBar = ({ stats }: { stats: { label: string, value: string | number }[] }) => {
  return (
    <div className="grid grid-cols-4 gap-4 mb-6">
      {stats.map((stat, i) => (
        <div key={i} className="bg-white p-4 rounded border border-gray-100 shadow-sm">
          <div className="text-xs text-gray-500 uppercase tracking-wide">{stat.label}</div>
          <div className="text-xl font-semibold mt-1">{stat.value}</div>
        </div>
      ))}
    </div>
  );
};

export default StatsBar;
