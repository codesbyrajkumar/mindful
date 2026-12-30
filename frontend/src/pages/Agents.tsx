import { useEffect, useState } from "react"
import { Bot, Play } from "lucide-react"
import {
    Button,
    Card,
    ErrorBox,
    Loading,
    PageTitle,
    WorkflowResult,
} from "../components/UI"
import { api, errorMessage, humanize } from "../lib/api"
import type { Agent, AgentName, Workflow } from "../lib/types"

export default function Agents() {
    const [agents, setAgents] = useState<Agent[]>([])
    const [selected, setSelected] = useState<AgentName>("research")
    const [question, setQuestion] = useState("")
    const [result, setResult] = useState<Workflow | null>(null)
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState("")

    useEffect(() => {
        api.agents()
            .then(setAgents)
            .catch((error) => setError(errorMessage(error)))
    }, [])

    async function run() {
        if (!question.trim()) return

        setBusy(true)
        setError("")
        setResult(null)

        try {
            setResult(await api.run(question, selected))
        } catch (error) {
            setError(errorMessage(error))
        } finally {
            setBusy(false)
        }
    }

    return (
        <>
            <PageTitle
                title="Agent Playground"
                description="Select an agent and inspect its tools and execution results."
            />

            <div className="mb-5 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
                {agents.map((agent) => (
                    <button
                        key={agent.id}
                        onClick={() => setSelected(agent.id)}
                        className={`rounded-xl border bg-slate-900 p-5 text-left ${selected === agent.id
                                ? "border-teal-500"
                                : "border-slate-800"
                            }`}
                    >
                        <Bot size={25} className="text-teal-400" />

                        <h3 className="mt-3 font-semibold">{agent.name}</h3>

                        <p className="mt-2 text-xs text-slate-400">
                            {agent.description}
                        </p>

                        <p className="mt-4 text-xs text-teal-400">
                            {agent.tools.length} tools
                        </p>
                    </button>
                ))}
            </div>

            <Card className="mb-5">
                <h2 className="mb-3 font-semibold">
                    {humanize(selected)}
                </h2>

                <textarea
                    className="w-full"
                    rows={4}
                    maxLength={2000}
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    placeholder="Enter a task for the selected agent..."
                />

                <div className="mt-4">
                    <Button
                        onClick={() => void run()}
                        disabled={busy || !question.trim()}
                    >
                        <Play size={16} />
                        Execute Agent
                    </Button>
                </div>

                <div className="mt-5 flex flex-wrap gap-2">
                    {agents
                        .find((agent) => agent.id === selected)
                        ?.tools.map((tool) => (
                            <span
                                key={tool.name}
                                className="rounded-lg bg-slate-800 px-3 py-1.5 text-xs"
                            >
                                {humanize(tool.name)}
                            </span>
                        ))}
                </div>
            </Card>

            <ErrorBox message={error} />

            {busy && <Loading text="Agent is executing..." />}

            {result && <WorkflowResult workflow={result} />}
        </>
    )
}