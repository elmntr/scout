import React, { useState } from 'react';

interface FilterBarProps {
  onFilterChange: (filters: { category: string, sort: string, search: string }) => void;
  onScan: () => void;
}

const FilterBar: React.FC<FilterBarProps> = ({ onFilterChange, onScan }) => {
  const [category, setCategory] = useState('all');
  const [sort, setSort] = useState('priority');
  const [search, setSearch] = useState('');

  const handleFilterChange = (newCategory: string, newSort: string, newSearch: string) => {
    setCategory(newCategory);
    setSort(newSort);
    setSearch(newSearch);
    onFilterChange({ category: newCategory, sort: newSort, search: newSearch });
  };

  return (
    <div className="flex items-center justify-between bg-white p-4 mb-4 rounded shadow-sm border border-gray-100">
      <div className="flex gap-4">
        {['all', 'urgent', 'work', 'finance', 'social', 'promo', 'spam'].map((cat) => (
          <button 
            key={cat}
            onClick={() => handleFilterChange(cat, sort, search)}
            className={`text-sm px-2 ${category === cat ? 'text-[#FF5C2E] underline underline-offset-8' : 'text-gray-600'}`}
          >
            {cat.charAt(0).toUpperCase() + cat.slice(1)}
          </button>
        ))}
      </div>
      <div className="flex gap-4 items-center">
        <input 
          type="text" 
          placeholder="Search scout..." 
          className="border-b border-gray-300 focus:outline-none focus:border-[#FF5C2E] text-sm py-1"
          onChange={(e) => handleFilterChange(category, sort, e.target.value)}
        />
        <button onClick={onScan} className="bg-[#FF5C2E] text-white text-sm px-4 py-2 rounded hover:bg-[#ff4e1a]">
          Scan now
        </button>
      </div>
    </div>
  );
};

export default FilterBar;
