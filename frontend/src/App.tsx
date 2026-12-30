import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from "react-router-dom"
import Layout from "./components/Layout"
import Overview from "./pages/Overview"
import Assistant from "./pages/Assistant"
import Agents from "./pages/Agents"
import Documents from "./pages/Documents"
import Search from "./pages/Search"
import SQL from "./pages/SQL"
import Reports from "./pages/Reports"
import Analytics from "./pages/Analytics"
import History from "./pages/History"
import Settings from "./pages/Settings"

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Overview />} />
          <Route path="assistant" element={<Assistant />} />
          <Route path="agents" element={<Agents />} />
          <Route path="documents" element={<Documents />} />
          <Route path="search" element={<Search />} />
          <Route path="sql" element={<SQL />} />
          <Route path="reports" element={<Reports />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="history" element={<History />} />
          <Route path="settings" element={<Settings />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}