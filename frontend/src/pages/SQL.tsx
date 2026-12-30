import { useEffect, useState } from "react"
import { Database, Play } from "lucide-react"
import {
    Button,
    Card,
    ErrorBox,
    Loading,
    PageTitle,
} from "../components/UI"
import { api, errorMessage, formatLatency } from "../lib/api"
import type { SQLResult } from "../lib/types"

export default function SQL() {
    const [mode, setMode] = useState<"natural" | "direct">("natural")
    const [query, setQuery] = useState("")
    const [schema, setSchema] = useState<Record<string, unknown>>({})
    const [result, setResult] = useState<SQLResult | null>(null)
    const [explanation, setExplanation] = useState("")
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState("")

    useEffect(() => {
        api.sqlSchema()
            .then(setSchema)
            .catch((error) => setError(errorMessage(error)))
    }, [])

    async function execute() {
        if (!query.trim()) return

        setBusy(true)
        setError("")
        setResult(null)
        setExplanation("")

        try {
            if (mode === "natural") {
                const response = await api.sqlAsk(query)
                setResult(response.result)
                setExplanation(response.explanation)
            } else {
                setResult(await api.sqlExecute(query))
            }
        } catch (error) {
            setError(errorMessage(error))
        } finally {
            setBusy(false)
        }
    }

    return (
        <>
            <PageTitle
                title="SQL Intelligence"
                description="Query synthetic enterprise data using natural language or read-only SQL."
            />

            <div className="grid gap-5 xl:grid-cols-[1fr_280px]">
                <div className="space-y-5">
                    <Card>
                        <div className="mb-4 flex gap-2">
                            {(["natural", "direct"] as const).map((item) => (
                                <button
                                    key={item}
                                    onClick={() => setMode(item)}
                                    className={`rounded-lg px-4 py-2 text-sm ${mode === item
                                            ? "bg-teal-600"
                                            : "bg-slate-800"
                                        }`}
                                >
                                    {item === "natural" ? "Natural Language" : "SQL Editor"}
                                </button>
                            ))}
                        </div>

                        <textarea
                            value={query}
                            onChange={(event) => setQuery(event.target.value)}
                            rows={5}
                            className="w-full font-mono text-sm"
                            placeholder={
                                mode === "natural"
                                    ? "What is the total revenue by department?"
                                    : "SELECT COUNT(*) FROM customers;"
                            }
                        />

                        <div className="mt-4">
                            <Button
                                onClick={() => void execute()}
                                disabled={busy || !query.trim()}
                            >
                                <Play size={16} />
                                Execute Query
                            </Button>
                        </div>
                    </Card>

                    <ErrorBox message={error} />

                    {busy && <Loading text="Executing read-only query..." />}

                    {result && (
                        <Card>
                            <h2 className="font-semibold">Query Results</h2>

                            {explanation && (
                                <p className="mt-3 text-sm text-slate-400">
                                    {explanation}
                                </p>
                            )}

                            <pre className="my-4 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-teal-400">
                                {result.sql}
                            </pre>

                            <div className="overflow-x-auto">
                                <table className="w-full text-left text-sm">
                                    <thead>
                                        <tr className="border-b border-slate-700">
                                            {result.columns.map((column) => (
                                                <th key={column} className="p-3 text-slate-400">
                                                    {column}
                                                </th>
                                            ))}
                                        </tr>
                                    </thead>

                                    <tbody>
                                        {result.rows.map((row, index) => (
                                            <tr key={index} className="border-b border-slate-800">
                                                {row.map((value, column) => (
                                                    <td key={column} className="p-3">
                                                        {String(value ?? "NULL")}
                                                    </td>
                                                ))}
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>

                            <p className="mt-4 text-xs text-slate-500">
                                {result.row_count} rows ·{" "}
                                {formatLatency(result.latency_ms)}
                                {result.truncated && " · Results truncated"}
                            </p>

                            <p className="mt-2 text-xs text-slate-500">
                                Monetary database values are stored in paise.
                            </p>
                        </Card>
                    )}
                </div>

                <Card className="h-fit">
                    <div className="mb-4 flex items-center gap-2">
                        <Database size={18} className="text-teal-400" />
                        <h2 className="font-semibold">Database Schema</h2>
                    </div>

                    {Object.entries(schema).map(([table, details]) => (
                        <details key={table} className="mb-3">
                            <summary className="cursor-pointer text-sm text-teal-400">
                                {table}
                            </summary>

                            <pre className="mt-2 max-h-64 overflow-auto text-xs text-slate-400">
                                {JSON.stringify(details, null, 2)}
                            </pre>
                        </details>
                    ))}
                </Card>
            </div>
        </>
    )
}