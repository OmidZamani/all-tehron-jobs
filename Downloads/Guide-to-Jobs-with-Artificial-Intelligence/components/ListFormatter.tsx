
import React from 'react';

interface ListFormatterProps {
  text: string;
}

const ListFormatter: React.FC<ListFormatterProps> = ({ text }) => {
  const parts = text.split(' / ').map(part => part.trim()).filter(part => part.length > 0);

  if (parts.length <= 1) {
    return <p className="text-gray-700 leading-relaxed">{text}</p>;
  }

  return (
    <ul className="list-disc list-inside text-gray-700 space-y-2 pr-4">
      {parts.map((part, index) => (
        <li key={index}>{part}</li>
      ))}
    </ul>
  );
};

export default ListFormatter;
