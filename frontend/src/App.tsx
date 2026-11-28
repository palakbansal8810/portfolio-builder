import { Editor } from './components/Editor';
import { UploadPanel } from './components/UploadPanel';
import { usePortfolioStore } from './store/usePortfolioStore';

export default function App() {
  const hasPortfolio = usePortfolioStore((s) => s.portfolioId !== null);
  return hasPortfolio ? <Editor /> : <UploadPanel />;
}
