
import React from 'react';
import { Job } from '../types';
import ListFormatter from './ListFormatter';

interface JobDetailsProps {
  job: Job;
}

const DetailSection: React.FC<{ title: string; children: React.ReactNode }> = ({ title, children }) => (
  <div className="mb-6">
    <h3 className="text-xl font-bold text-gray-800 border-b-2 border-blue-200 pb-2 mb-3">{title}</h3>
    {children}
  </div>
);

const JobDetails: React.FC<JobDetailsProps> = ({ job }) => {
  return (
    <div className="bg-white p-6 md:p-8 rounded-lg shadow-lg h-full animate-fade-in">
      <h2 className="text-3xl font-bold text-blue-600 mb-6">{job.title}</h2>
      
      <DetailSection title="معرفی دوره (Pitch)">
        <p className="text-gray-700 leading-relaxed">{job.pitch}</p>
      </DetailSection>

      <DetailSection title="استفاده کلیدی ChatGPT">
        <ListFormatter text={job.keyUse} />
      </DetailSection>

      <DetailSection title="پرامپت‌های آماده">
        <ListFormatter text={job.prompts} />
      </DetailSection>

      <DetailSection title="ایده مینی اتوماسیون">
        <p className="text-gray-700 leading-relaxed">{job.automation}</p>
      </DetailSection>
      
      <DetailSection title="KPI قابل سنجش">
        <ListFormatter text={job.kpi} />
      </DetailSection>
    </div>
  );
};

export default JobDetails;
