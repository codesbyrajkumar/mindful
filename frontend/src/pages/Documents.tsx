import { useEffect, useState } from "react"
import { FileText, Trash2, Upload } from "lucide-react"
import {
    Button,
    Card,
    ErrorBox,
    Loading,
    PageTitle,
    Status,
} from "../components/UI"
import { api, errorMessage } from "../lib/api"
import type { Document } from "../lib/types"

export default function Documents() {
    const [documents, setDocuments] = useState<Document[]>([])
    const [file, setFile] = useState<File | null>(null)
    const [loading, setLoading] = useState(true)
    const [busy, setBusy] = useState(false)
    const [error, setError] = useState("")

    useEffect(() => {
        api.documents()
            .then(setDocuments)
            .catch((error) => setError(errorMessage(error)))
            .finally(() => setLoading(false))
    }, [])

    async function upload() {
        if (!file) return

        setBusy(true)
        setError("")

        try {
            await api.upload(file)
            setDocuments(await api.documents())
            setFile(null)
        } catch (error) {
            setError(errorMessage(error))
        } finally {
            setBusy(false)
        }
    }

    async function remove(document: Document) {
        if (!window.confirm(`Delete ${document.filename}?`)) return

        setBusy(true)
        setError("")

        try {
            await api.deleteDocument(document.id)
            setDocuments(await api.documents())
        } catch (error) {
            setError(errorMessage(error))
        } finally {
            setBusy(false)
        }
    }

    return (
        <>
            <PageTitle
                title="Document Management"
                description="Upload and manage your enterprise knowledge base."
            />

            <Card className="mb-5">
                <div className="flex flex-col items-center gap-4 rounded-xl border-2 border-dashed border-slate-700 p-8">
                    <Upload size={30} className="text-teal-400" />

                    <p className="text-sm text-slate-400">
                        PDF, DOCX, TXT and CSV — maximum 20 MB
                    </p>

                    <input
                        type="file"
                        accept=".pdf,.docx,.txt,.csv"
                        className="max-w-full text-sm"
                        onChange={(event) =>
                            setFile(event.target.files?.[0] ?? null)
                        }
                    />

                    <Button
                        onClick={() => void upload()}
                        disabled={!file || busy}
                    >
                        {busy ? "Processing..." : "Upload Document"}
                    </Button>
                </div>
            </Card>

            <ErrorBox message={error} />

            {loading ? (
                <Loading />
            ) : (
                <Card>
                    <h2 className="mb-4 font-semibold">
                        Knowledge Base ({documents.length})
                    </h2>

                    <div className="space-y-3">
                        {documents.map((document) => (
                            <div
                                key={document.id}
                                className="flex flex-wrap items-center gap-4 rounded-lg border border-slate-800 p-4"
                            >
                                <FileText className="text-teal-400" />

                                <div className="min-w-0 flex-1">
                                    <p className="break-all text-sm font-medium">
                                        {document.filename}
                                    </p>

                                    <p className="mt-1 text-xs text-slate-500">
                                        {document.chunk_count} chunks ·{" "}
                                        {(document.file_size / 1024).toFixed(1)} KB
                                    </p>
                                </div>

                                <Status value={document.status} />

                                <button
                                    aria-label={`Delete ${document.filename}`}
                                    disabled={busy}
                                    onClick={() => void remove(document)}
                                    className="rounded-lg p-2 text-red-400 hover:bg-red-950"
                                >
                                    <Trash2 size={17} />
                                </button>
                            </div>
                        ))}

                        {documents.length === 0 && (
                            <p className="text-sm text-slate-400">
                                No documents uploaded.
                            </p>
                        )}
                    </div>
                </Card>
            )}
        </>
    )
}