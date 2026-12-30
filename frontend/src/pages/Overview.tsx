import { useEffect, useState } from "react"
import {
    Activity,
    Bot,
    Clock,
    Cpu,
    Database,
    Workflow,
} from "lucide-react"
import {
    Card,
    ErrorBox,
    Loading,
    PageTitle,
    Status,
} from "../components/UI"
import { api, errorMessage, formatLatency } from "../lib/api"
import type { Agent, Summary } from "../lib/types"

export default function Overview() {
    const [agents, setAgents] = useState<Agent[]>([])
    const [summary, setSummary] = useState<Summary | null>(null)
    const [error, setError] = useState("")

    useEffect(() => {
        Promise.all([api.agents(), api.summary()])
            .then(([agents, summary]) => {
                setAgents(agents)
                setSummary(summary)
            })
            .catch((error) => setError(errorMessage(error)))
    }, [])

    if (error) return <ErrorBox message={error} />
    if (!summary) return <Loading />

    const metrics = [
        { label: "AI Agents", value: agents.length, icon: Bot },
        {
            label: "Executions",
            value: summary.total_executions,
            icon: Workflow,
        },
        {
            label: "Completion Rate",
            value: `${(summary.completion_rate * 100).toFixed(1)}%`,
            icon: Activity,
        },
        {
            label: "Average Latency",
            value: formatLatency(summary.average_latency_ms),
            icon: Clock,
        },
        {
            label: "AI Requests",
            value: summary.ai_requests,
            icon: Cpu,
        },
        {
            label: "Tool Calls",
            value: summary.tool_calls,
            icon: Database,
        },
    ]

    return (
        <>
            <PageTitle
                title="Intelligence Overview"
                description="Monitor enterprise AI agents and workflow performance."
            />

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                {metrics.map((metric) => {
                    const Icon = metric.icon

                    return (
                        <Card key={metric.label}>
                            <div className="flex items-center justify-between">
                                <p className="text-sm text-slate-400">
                                    {metric.label}
                                </p>

                                <Icon size={21} className="text-teal-400" />
                            </div>

                            <p className="mt-5 text-3xl font-semibold">
                                {metric.value}
                            </p>
                        </Card>
                    )
                })}
            </div>

            <h2 className="mb-4 mt-8 text-lg font-semibold">
                Intelligence Agents
            </h2>

            <div className="grid gap-4 md:grid-cols-2">
                {agents.map((agent) => (
                    <Card key={agent.id}>
                        <div className="flex items-center justify-between">
                            <Bot size={25} className="text-teal-400" />
                            <Status value={agent.status} />
                        </div>

                        <h3 className="mt-4 font-semibold">{agent.name}</h3>

                        <p className="mt-2 text-sm text-slate-400">
                            {agent.description}
                        </p>

                        <p className="mt-4 text-xs text-teal-400">
                            {agent.tools.length} authorized tools
                        </p>
                    </Card>
                ))}
            </div>
        </>
    )
}