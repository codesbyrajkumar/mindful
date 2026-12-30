import { useState } from "react"
import { Send, Sparkles } from "lucide-react"
import {
    Button,
    Card,
    ErrorBox,
    Loading,
    PageTitle,
    WorkflowResult,
} from "../components/UI"
import { api, errorMessage } from "../lib/api"
import type { Workflow } from "../lib/types"

const examples = [
    "Explain the expense reimbursement policy.",
    "How many customers are in the database?",
    "Count expenses with missing receipts above the policy threshold.",
    "Generate a report on expense receipt compliance.",
]

export default function Assistant() {
    const [question, setQuestion] = useState("")
    const [workflows, setWorkflows] = useState<Workflow[]>([])
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState("")

    async function submit(text: string) {
        if (!text.trim() || busy) return

        setBusy(true)
        setError("")

        try {
            const result = await api.run(text.trim())
            setWorkflows((previous) => [...previous, result])
            setQuestion("")
        } catch (error) {
            setError(errorMessage(error))
        } finally {
            setBusy(false)
        }
    }

    return (
        <>
            <PageTitle
                title="AI Assistant"
                description="Ask questions across enterprise documents and business data."
            />

            {workflows.length === 0 && (
                <Card className="mb-5">
                    <Sparkles size={28} className="text-teal-400" />

                    <h2 className="mt-4 text-xl font-semibold">
                        What would you like to investigate?
                    </h2>

                    <div className="mt-5 grid gap-3 md:grid-cols-2">
                        {examples.map((example) => (
                            <button
                                key={example}
                                disabled={busy}
                                onClick={() => setQuestion(example)}
                                className="rounded-lg border border-slate-700 p-4 text-left text-sm text-slate-300 hover:border-teal-500"
                            >
                                {example}
                            </button>
                        ))}
                    </div>
                </Card>
            )}

            <div className="space-y-5">
                {workflows.map((workflow) => (
                    <div key={workflow.execution_id} className="space-y-3">
                        <div className="ml-auto max-w-xl rounded-xl bg-teal-950 p-4 text-sm">
                            {workflow.question}
                        </div>

                        <WorkflowResult workflow={workflow} />
                    </div>
                ))}

                {busy && <Loading text="Executing intelligence workflow..." />}

                <ErrorBox message={error} />

                <Card>
                    <form
                        className="space-y-3"
                        onSubmit={(event) => {
                            event.preventDefault()
                            void submit(question)
                        }}
                    >
                        <textarea
                            value={question}
                            onChange={(event) => setQuestion(event.target.value)}
                            placeholder="Ask Mindful anything about your enterprise data..."
                            rows={3}
                            maxLength={2000}
                            className="w-full"
                        />

                        <div className="flex items-center justify-between">
                            <p className="text-xs text-slate-500">
                                Automatic agent routing
                            </p>

                            <Button type="submit" disabled={busy || !question.trim()}>
                                <Send size={16} />
                                Send
                            </Button>
                        </div>
                    </form>
                </Card>
            </div>
        </>
    )
}