import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import ChatView from './components/ChatView';
import ArchiveView from './components/ArchiveView';
import AnalyticsView from './components/AnalyticsView';
import UsageView from './components/UsageView';
import TicketQueueView from './components/TicketQueueView';
import TaskBoardView from './components/TaskBoardView';
import SkillView from './components/SkillView';
import SkillsMatrixPage from './components/SkillsMatrixPage';
import NeuronTreeView from './components/NeuronTreeView';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/role/:roleKey" element={<ChatView />} />
        <Route path="/agent/:id" element={<ChatView />} />
        <Route path="/skill/:skillId" element={<SkillView />} />
        <Route path="/skills" element={<SkillsMatrixPage />} />
        <Route path="/archives" element={<ArchiveView />} />
        <Route path="/analytics" element={<AnalyticsView />} />
        <Route path="/usage" element={<UsageView />} />
        <Route path="/tickets" element={<TicketQueueView />} />
        <Route path="/tasks" element={<TaskBoardView />} />
        <Route path="/neurons" element={<NeuronTreeView />} />
      </Routes>
    </BrowserRouter>
  );
}
