
import React, { useState, useRef, useEffect } from 'react';
import { Job } from './types';
import { jobs } from './data/jobs';
import JobList from './components/JobList';
import JobDetails from './components/JobDetails';

const App: React.FC = () => {
  const [selectedJobId, setSelectedJobId] = useState<number | null>(null);
  const detailsRef = useRef<HTMLDivElement>(null);
  
  const selectedJob = jobs.find(job => job.id === selectedJobId) || null;

  const handleSelectJob = (id: number) => {
    setSelectedJobId(id);
  };
  
  useEffect(() => {
    if (selectedJobId !== null && window.innerWidth <= 768) {
      detailsRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }, [selectedJobId]);

  return (
    <div className="min-h-screen bg-gray-100">
        <header className="bg-white shadow-md p-4 text-center">
            <h1 className="text-2xl md:text-3xl font-bold text-gray-800">راهنمای کاربرد ChatGPT در مشاغل</h1>
        </header>

        <main className="container mx-auto p-4 md:p-8">
            <div className="flex flex-col md:flex-row gap-8">
                <aside className="w-full md:w-1/3 lg:w-1/4 job-list-container md:h-[calc(100vh-120px)] md:overflow-y-auto">
                    <h2 className="text-xl font-bold mb-4 p-2 text-gray-700">لیست مشاغل</h2>
                    <JobList jobs={jobs} selectedJobId={selectedJobId} onSelectJob={handleSelectJob} />
                </aside>
                
                <section ref={detailsRef} className="w-full md:w-2/3 lg:w-3/4">
                    {selectedJob ? (
                        <JobDetails job={selectedJob} />
                    ) : (
                        <div className="flex items-center justify-center bg-white p-8 rounded-lg shadow-lg h-full text-center">
                            <div>
                                <h3 className="text-2xl font-bold text-gray-600 mb-2">به راهنمای مشاغل خوش آمدید</h3>
                                <p className="text-gray-500">برای مشاهده جزئیات، یک شغل را از لیست سمت راست انتخاب کنید.</p>
                            </div>
                        </div>
                    )}
                </section>
            </div>
        </main>
    </div>
  );
};

export default App;
