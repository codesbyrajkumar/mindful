import type {
    Agent,
    AgentName,
    Document,
    Execution,
    Report,
    ReportDetails,
    SearchResult,
    SQLAnswer,
    SQLResult,
    Summary,
    Workflow,
} from "./types"

async function request<T>(
    path: string,
    options: RequestInit = {},
): Promise<T> {
    const headers = new Headers(options.headers)

    if (options.body && !(options.body instanceof FormData)) {
        headers.set("Content-Type", "application/json")
    }

    const response = await fetch(`/api${path}`, {
        ...options,
        headers,
        signal: options.signal ?? AbortSignal.timeout(100000),
    })

    if (!response.ok) {
        const body = await response.json().catch(() => null)

        throw new Error(
            typeof body?.detail === "string"
                ? body.detail
                : body?.detail
                    ? JSON.stringify(body.detail)
                    : `Request failed: ${response.status}`,
        )
    }

    if (response.status === 204) {
        return undefined as T
    }

    return response.json() as Promise<T>
}

export const api = {
    health: () => request<Record<string, unknown>>("/health"),

    overview: () => request<Record<string, unknown>>("/overview"),

    settings: () => request<Record<string, unknown>>("/settings"),

    agents: () => request<Agent[]>("/agents"),

    summary: () => request<Summary>("/executions/summary"),

    run: (question: string, agent?: AgentName) =>
        request<Workflow>("/agents/run", {
            method: "POST",
            body: JSON.stringify({
                question,
                agent: agent ?? null,
            }),
        }),

    executions: () => request<Execution[]>("/executions"),

    execution: (id: string) =>
        request<Workflow>(`/executions/${encodeURIComponent(id)}`),

    documents: () => request<Document[]>("/documents"),

    upload: (file: File) => {
        const form = new FormData()
        form.append("file", file)

        return request<Document>("/documents/upload", {
            method: "POST",
            body: form,
        })
    },

    deleteDocument: (id: string) =>
        request<unknown>(`/documents/${encodeURIComponent(id)}`, {
            method: "DELETE",
        }),

    search: async (query: string, topK = 5) => {
        const response = await request<
            SearchResult[] | { results: SearchResult[] }
        >("/search", {
            method: "POST",
            body: JSON.stringify({
                query,
                top_k: topK,
            }),
        })

        return Array.isArray(response)
            ? response
            : response.results
    },

    reports: () => request<Report[]>("/reports"),

    report: (id: string) =>
        request<ReportDetails>(`/reports/${encodeURIComponent(id)}`),

    downloadReport: (id: string) =>
        `/api/reports/${encodeURIComponent(id)}/download`,

    sqlSchema: () =>
        request<Record<string, unknown>>("/sql/schema"),

    sqlAsk: (question: string) =>
        request<SQLAnswer>("/sql/ask", {
            method: "POST",
            body: JSON.stringify({ question }),
        }),

    sqlExecute: (sql: string) =>
        request<SQLResult>("/sql/execute", {
            method: "POST",
            body: JSON.stringify({ sql }),
        }),

    financialSummary: () =>
        request<Record<string, unknown>>("/sql/financial-summary"),
}

export function formatLatency(ms: number) {
    return ms >= 1000
        ? `${(ms / 1000).toFixed(2)} s`
        : `${ms.toFixed(1)} ms`
}

export function humanize(value: string) {
    return value.replaceAll("_", " ")
}

export function errorMessage(error: unknown) {
    return error instanceof Error
        ? error.message
        : "An unexpected error occurred"
}