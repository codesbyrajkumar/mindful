import type { ReactNode } from "react"
import { LoaderCircle, AlertCircle } from "lucide-react"
import ReactMarkdown from "react-markdown"
import type { Workflow } from "../lib/types"
import { formatLatency, humanize } from "../lib/api"

export function Card({
    children,
    className = "",
}: {
    children: ReactNode
    className?: string
}) {
    return (
        <section
            className={`rounded-xl border border-slate-800 bg-slate-900 p-5 ${className}`}
        >
            {children}
        </section>
    )
}

export function PageTitle({
    title,
    description,
}: {
    title: string
    description: string
}) {
    return (
        <div className="mb-7">
            <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">
                {title}
            </h1>
            <p className="mt-2 text-sm text-slate-400">
                {description}
            </p>
        </div>
    )
}

export function Button({
    children,
    onClick,
    disabled = false,
    type = "button",
}: {
    children: ReactNode
    onClick?: () => void
    disabled?: boolean
    type?: "button" | "submit"
}) {
    return (
        <button
            type={type}
            onClick={onClick}
            disabled={disabled}
            className="inline-flex items-center justify-center gap-2 rounded-lg bg-teal-600 px-4 py-2.5 text-sm font-medium text-white transition hover:bg-teal-500"
        >
            {children}
        </button>
    )
}

export function Loading({
    text = "Loading...",
}: {
    text?: string
}) {
    return (
        <div className="flex min-h-40 flex-col items-center justify-center gap-3 text-slate-400">
            <LoaderCircle className="animate-spin text-teal-400" />
            <p className="text-sm">{text}</p>
        </div>
    )
}

export function ErrorBox({ message }: { message: string }) {
    if (!message) return null

    return (
        <div className="flex items-start gap-3 rounded-lg border border-red-900 bg-red-950/40 p-4 text-sm text-red-300">
            <AlertCircle size={18} className="shrink-0" />
            {message}
        </div>
    )
}

export function Status({ value }: { value: string }) {
    const color =
        value === "completed" ||
            value === "ready" ||
            value === "available"
            ? "bg-emerald-500/10 text-emerald-400"
            : value === "failed"
                ? "bg-red-500/10 text-red-400"
                : "bg-amber-500/10 text-amber-400"

    return (
        <span className={`rounded-full px-3 py-1 text-xs capitalize ${color}`}>
            {humanize(value)}
        </span>
    )
}

export function Markdown({ content }: { content: string }) {
    return (
        <div className="markdown text-sm text-slate-200">
            <ReactMarkdown>{content}</ReactMarkdown>
        </div>
    )
}

export function WorkflowResult({
    workflow,
}: {
    workflow: Workflow
}) {
    const citations = workflow.results.flatMap(
        (result) => result.citations,
    )

    const uniqueCitations = Array.from(
        new Map(
            citations.map((citation) => [
                `${citation.chunk_id}:${citation.quote}`,
                citation,
            ]),
        ).values(),
    )

    return (
        <div className="space-y-4">
            <Card>
                <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                    <h2 className="font-semibold">Intelligence response</h2>
                    <Status value={workflow.status} />
                </div>

                <Markdown content={workflow.answer} />

                <div className="mt-5 flex flex-wrap gap-4 border-t border-slate-800 pt-4 text-xs text-slate-400">
                    <span>Intent: {humanize(workflow.intent)}</span>
                    <span>{formatLatency(workflow.latency_ms)}</span>
                    <span>{workflow.usage.requests ?? 0} AI requests</span>
                    <span>{workflow.usage.tool_calls ?? 0} tool calls</span>
                    <span>{workflow.usage.total_tokens ?? 0} tokens</span>
                </div>
            </Card>

            {uniqueCitations.length > 0 && (
                <Card>
                    <h2 className="mb-4 font-semibold">Evidence and citations</h2>

                    <div className="space-y-3">
                        {uniqueCitations.map((citation, index) => (
                            <div
                                key={index}
                                className="rounded-lg border border-slate-800 bg-slate-950 p-4"
                            >
                                <p className="text-sm font-medium text-teal-400">
                                    [{citation.source_id}] {citation.filename}
                                    {citation.page_number !== null &&
                                        ` — Page ${citation.page_number}`}
                                </p>

                                <p className="mt-2 text-sm text-slate-400">
                                    {citation.quote}
                                </p>
                            </div>
                        ))}
                    </div>
                </Card>
            )}

            <Card>
                <h2 className="mb-4 font-semibold">Execution trace</h2>

                <div className="space-y-3">
                    {workflow.traces.map((trace) => (
                        <details
                            key={trace.id}
                            className="rounded-lg border border-slate-800 p-3"
                        >
                            <summary className="cursor-pointer text-sm">
                                {trace.step}. {humanize(trace.agent)} —{" "}
                                {humanize(trace.tool)}
                                <span className="ml-3 text-xs text-slate-400">
                                    {formatLatency(trace.latency_ms)}
                                </span>
                            </summary>

                            <div className="mt-3">
                                <Status value={trace.status} />
                            </div>

                            <pre className="mt-3 max-h-64 overflow-auto rounded bg-slate-950 p-3 text-xs">
                                {JSON.stringify(
                                    {
                                        arguments: trace.arguments,
                                        result: trace.result,
                                        error: trace.error,
                                    },
                                    null,
                                    2,
                                )}
                            </pre>
                        </details>
                    ))}

                    {workflow.traces.length === 0 && (
                        <p className="text-sm text-slate-400">
                            No tools executed.
                        </p>
                    )}
                </div>
            </Card>
        </div>
    )
}