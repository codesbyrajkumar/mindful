import { useEffect, useState } from "react"
import {
    Card,
    ErrorBox,
    Loading,
    PageTitle,
    Status,
    WorkflowResult,
} from "../components/UI"
import { api, errorMessage, formatLatency, humanize } from "../lib/api"
import type { Execution, Workflow } from "../lib/types"

export default function History() {
    const [executions, setExecutions] = useState<Execution[]>([])
    const [selected, setSelected] = useState<Workflow | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState("")

    useEffect(() => {
        api.executions()
            .then(setExecutions)
            .catch((error) => setError(errorMessage(error)))
            .finally(() => setLoading(false))
    }, [])

    async function view(id: string) {
        setError("")

        try {
            setSelected(await api.execution(id))
        } catch (error) {
            setError(errorMessage(error))
        }
    }

    return (
        <>
            <PageTitle
                title="Execution History"
                description="Inspect persisted workflows, agent results and tool execution traces."
            />

            <ErrorBox message={error} />

            {loading ? (
                <Loading />
            ) : (
                <Card className="mb-5">
                    <div className="overflow-x-auto">
                        <table className="w-full text-left text-sm">
                            <thead>
                                <tr className="border-b border-slate-700 text-slate-400">
                                    {["Query", "Intent", "Status", "Tools", "Latency", "Details"].map(
                                        (heading) => (
                                            <th key={heading} className="p-3">
                                                {heading}
                                            </th>
                                        ),
                                    )}
                                </tr>
                            </thead>

                            <tbody>
                                {executions.map((execution) => (
                                    <tr
                                        key={execution.id}
                                        className="border-b border-slate-800"
                                    >
                                        <td className="min-w-56 p-3">
                                            {execution.query}
                                        </td>

                                        <td className="p-3 capitalize">
                                            {humanize(execution.intent)}
                                        </td>

                                        <td className="p-3">
                                            <Status value={execution.status} />
                                        </td>

                                        <td className="p-3">{execution.tool_calls}</td>

                                        <td className="whitespace-nowrap p-3">
                                            {formatLatency(execution.latency_ms)}
                                        </td>

                                        <td className="p-3">
                                            <button
                                                onClick={() => void view(execution.id)}
                                                className="text-teal-400 hover:underline"
                                            >
                                                Inspect
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>

                        {executions.length === 0 && (
                            <p className="py-8 text-center text-sm text-slate-500">
                                No workflows recorded.
                            </p>
                        )}
                    </div>
                </Card>
            )}

            {selected && <WorkflowResult workflow={selected} />}
        </>
    )
}