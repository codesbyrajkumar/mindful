import { useEffect, useState } from "react"
import {
    BarChart,
    Bar,
    CartesianGrid,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    PieChart,
    Pie,
    Cell,
} from "recharts"
import {
    Card,
    ErrorBox,
    Loading,
    PageTitle,
} from "../components/UI"
import { api, errorMessage, formatLatency } from "../lib/api"
import type { Execution, Summary } from "../lib/types"

export default function Analytics() {
    const [summary, setSummary] = useState<Summary | null>(null)
    const [executions, setExecutions] = useState<Execution[]>([])
    const [error, setError] = useState("")

    useEffect(() => {
        Promise.all([api.summary(), api.executions()])
            .then(([summary, executions]) => {
                setSummary(summary)
                setExecutions(executions)
            })
            .catch((error) => setError(errorMessage(error)))
    }, [])

    if (error) return <ErrorBox message={error} />
    if (!summary) return <Loading />

    const statuses = [
        { name: "Completed", value: summary.completed, color: "#14b8a6" },
        { name: "Partial", value: summary.partial, color: "#f59e0b" },
        { name: "Failed", value: summary.failed, color: "#ef4444" },
        {
            name: "Insufficient Evidence",
            value: summary.insufficient_evidence,
            color: "#64748b",
        },
    ]

    const latency = executions
        .slice(0, 15)
        .reverse()
        .map((execution, index) => ({
            name: `Run ${index + 1}`,
            seconds: Number((execution.latency_ms / 1000).toFixed(2)),
        }))

    return (
        <>
            <PageTitle
                title="Workflow Analytics"
                description="Monitor actual execution metrics and AI resource consumption."
            />

            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
                {[
                    ["Total Executions", summary.total_executions],
                    ["AI Requests", summary.ai_requests],
                    ["Total Tokens", summary.input_tokens + summary.output_tokens],
                    ["Average Latency", formatLatency(summary.average_latency_ms)],
                ].map(([label, value]) => (
                    <Card key={label}>
                        <p className="text-sm text-slate-400">{label}</p>
                        <p className="mt-4 text-2xl font-semibold">{value}</p>
                    </Card>
                ))}
            </div>

            <div className="mt-5 grid gap-5 xl:grid-cols-2">
                <Card>
                    <h2 className="mb-5 font-semibold">Execution Outcomes</h2>

                    {summary.total_executions > 0 ? (
                        <div className="h-64">
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Pie
                                        data={statuses.filter((item) => item.value > 0)}
                                        dataKey="value"
                                        nameKey="name"
                                        innerRadius={55}
                                        outerRadius={90}
                                    >
                                        {statuses
                                            .filter((item) => item.value > 0)
                                            .map((item) => (
                                                <Cell key={item.name} fill={item.color} />
                                            ))}
                                    </Pie>

                                    <Tooltip
                                        contentStyle={{
                                            background: "#0f172a",
                                            border: "1px solid #334155",
                                        }}
                                    />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    ) : (
                        <p className="py-16 text-center text-sm text-slate-500">
                            No executions recorded.
                        </p>
                    )}

                    <div className="grid grid-cols-2 gap-3">
                        {statuses.map((item) => (
                            <div key={item.name} className="flex items-center gap-2 text-xs">
                                <span
                                    className="size-2 rounded-full"
                                    style={{ background: item.color }}
                                />

                                {item.name}: {item.value}
                            </div>
                        ))}
                    </div>
                </Card>

                <Card>
                    <h2 className="mb-5 font-semibold">Recent Workflow Latency</h2>

                    <div className="h-72">
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={latency}>
                                <CartesianGrid stroke="#1e293b" vertical={false} />

                                <XAxis dataKey="name" stroke="#64748b" fontSize={11} />

                                <YAxis stroke="#64748b" fontSize={11} />

                                <Tooltip
                                    contentStyle={{
                                        background: "#0f172a",
                                        border: "1px solid #334155",
                                    }}
                                />

                                <Bar
                                    dataKey="seconds"
                                    name="Latency (seconds)"
                                    fill="#14b8a6"
                                    radius={[4, 4, 0, 0]}
                                />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </Card>
            </div>
        </>
    )
}