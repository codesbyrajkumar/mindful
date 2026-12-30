export type AgentName =
    | "research"
    | "data_analyst"
    | "compliance"
    | "report"

export interface Citation {
    source_id: string
    chunk_id: string
    document_id: string
    filename: string
    page_number: number | null
    quote: string
    score: number
}

export interface Agent {
    id: AgentName
    name: string
    description: string
    status: string
    tools: {
        name: string
        description: string
        parameters: Record<string, unknown>
    }[]
}

export interface ToolTrace {
    id: string
    step: number
    agent: AgentName
    tool: string
    arguments: Record<string, unknown>
    result: unknown
    status: string
    latency_ms: number
    error: string | null
}

export interface AgentResult {
    agent: AgentName
    answer: string
    status: string
    citations: Citation[]
    data: Record<string, unknown>
    error?: string | null
}

export interface Workflow {
    execution_id: string
    question: string
    intent: string
    agents: AgentName[]
    status: string
    answer: string
    results: AgentResult[]
    traces: ToolTrace[]
    usage: Record<string, number>
    latency_ms: number
}

export interface Summary {
    total_executions: number
    completed: number
    partial: number
    failed: number
    insufficient_evidence: number
    tool_calls: number
    ai_requests: number
    input_tokens: number
    output_tokens: number
    average_latency_ms: number
    completion_rate: number
}

export interface Document {
    id: string
    filename: string
    file_type: string
    file_size: number
    page_count: number
    chunk_count: number
    status: string
    created_at: string
}

export interface SearchResult {
    chunk_id: string
    document_id: string
    filename: string
    content: string
    page_number: number | null
    score: number
    semantic_rank: number | null
    keyword_rank: number | null
}

export interface Execution {
    id: string
    query: string
    intent: string
    agents: AgentName[]
    status: string
    tool_calls: number
    ai_requests: number
    input_tokens: number
    output_tokens: number
    latency_ms: number
    created_at: string
}

export interface Report {
    id: string
    execution_id: string | null
    title: string
    citation_count: number
    created_at: string
}

export interface ReportDetails {
    id: string
    title: string
    content: string
    citations: Citation[]
    execution_id: string | null
    created_at: string
}

export interface SQLResult {
    sql: string
    columns: string[]
    rows: unknown[][]
    row_count: number
    truncated: boolean
    latency_ms: number
}

export interface SQLAnswer {
    question: string
    explanation: string
    result: SQLResult
    statistics: Record<string, unknown>
    chart: unknown
    provider: string
    model: string
    latency_ms: number
}