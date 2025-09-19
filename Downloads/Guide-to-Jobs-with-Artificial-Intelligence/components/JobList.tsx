
import React from 'react';
import { Job } from '../types';

interface JobListProps {
  jobs: Job[];
  selectedJobId: number | null;
  onSelectJob: (id: number) => void;
}

const JobList: React.FC<JobListProps> = ({ jobs, selectedJobId, onSelectJob }) => {
  return (
    <div className="bg-white rounded-lg shadow-md">
      {jobs.map((job) => (
        <button
          key={job.id}
          onClick={() => onSelectJob(job.id)}
          className={`w-full text-right p-4 border-b border-gray-200 last:border-b-0 hover:bg-gray-100 focus:outline-none focus:bg-blue-100 transition-colors duration-200 ${
            selectedJobId === job.id ? 'bg-blue-500 text-white hover:bg-blue-600' : 'text-gray-700'
          }`}
        >
          {job.title}
        </button>
      ))}
    </div>
  );
};

export default JobList;
