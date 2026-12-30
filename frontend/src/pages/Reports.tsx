import { useEffect, useState } from "react"
import { Download, FileText } from "lucide-react"
import {
    Card,
    ErrorBox,
    Loading,
    Markdown,
    PageTitle,
} from "../components/UI"
import { api, errorMessage } from "../lib/api"
import type { Report, ReportDetails } from "../lib/types"

export default function Reports() {
    const [reports, setReports] = useState<Report[]>([])
    const [selected, setSelected] = useState<ReportDetails | null>(null)
    const [loading, setLoading] = useState(true)
    const [error, setError] = useState("")

    useEffect(() => {
        api.reports()
            .then(setReports)
            .catch((error) => setError(errorMessage(error)))
            .finally(() => setLoading(false))
    }, [])

    async function view(id: string) {
        setError("")

        try {
            setSelected(await api.report(id))
        } catch (error) {
            setError(errorMessage(error))
        }
    }

    return (
        <>
            <PageTitle
                title="Intelligence Reports"
                description="Review and download generated enterprise reports."
            />

            <ErrorBox message={error} />

            {loading ? (
                <Loading />
            ) : (
                <div className="grid gap-5 xl:grid-cols-[320px_1fr]">
                    <Card className="h-fit">
                        <h2 className="mb-4 font-semibold">
                            Reports ({reports.length})
                        </h2>

                        <div className="space-y-3">
                            {reports.map((report) => (
                                <button
                                    key={report.id}
                                    onClick={() => void view(report.id)}
                                    className="w-full rounded-lg border border-slate-800 p-4 text-left hover:border-teal-500"
                                >
                                    <FileText size={20} className="text-teal-400" />

                                    <p className="mt-2 text-sm font-medium">
                                        {report.title}
                                    </p>

                                    <p className="mt-2 text-xs text-slate-500">
                                        {report.citation_count} citations
                                    </p>

                                    <p className="mt-1 text-xs text-slate-500">
                                        {report.created_at}
                                    </p>
                                </button>
                            ))}

                            {reports.length === 0 && (
                                <p className="text-sm text-slate-400">
                                    Generate a report using the AI Assistant.
                                </p>
                            )}
                        </div>
                    </Card>

                    <Card>
                        {selected ? (
                            <>
                                <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
                                    <h2 className="font-semibold">{selected.title}</h2>

                                    <a
                                        href={api.downloadReport(selected.id)}
                                        className="flex items-center gap-2 rounded-lg bg-teal-600 px-4 py-2 text-sm"
                                    >
                                        <Download size={16} />
                                        Download
                                    </a>
                                </div>

                                <Markdown content={selected.content} />
                            </>
                        ) : (
                            <div className="flex min-h-48 items-center justify-center text-sm text-slate-500">
                                Select a report to preview its contents.
                            </div>
                        )}
                    </Card>
                </div>
            )}
        </>
    )
}