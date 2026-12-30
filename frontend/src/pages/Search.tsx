import { useState } from "react"
import { Search as SearchIcon } from "lucide-react"
import {
    Button,
    Card,
    ErrorBox,
    Loading,
    PageTitle,
} from "../components/UI"
import { api, errorMessage } from "../lib/api"
import type { SearchResult } from "../lib/types"

export default function Search() {
    const [query, setQuery] = useState("")
    const [topK, setTopK] = useState(5)
    const [results, setResults] = useState<SearchResult[]>([])
    const [busy, setBusy] = useState(false)
    const [searched, setSearched] = useState(false)
    const [error, setError] = useState("")

    async function search() {
        if (!query.trim()) return

        setBusy(true)
        setError("")

        try {
            setResults(await api.search(query, topK))
            setSearched(true)
        } catch (error) {
            setError(errorMessage(error))
        } finally {
            setBusy(false)
        }
    }

    return (
        <>
            <PageTitle
                title="Search Explorer"
                description="Explore hybrid semantic and keyword retrieval results."
            />

            <Card className="mb-5">
                <form
                    className="flex flex-wrap gap-3"
                    onSubmit={(event) => {
                        event.preventDefault()
                        void search()
                    }}
                >
                    <input
                        className="min-w-48 flex-1"
                        value={query}
                        maxLength={2000}
                        onChange={(event) => setQuery(event.target.value)}
                        placeholder="Search enterprise documents..."
                    />

                    <select
                        aria-label="Number of results"
                        value={topK}
                        onChange={(event) => setTopK(Number(event.target.value))}
                    >
                        {[3, 5, 10, 20].map((number) => (
                            <option key={number} value={number}>
                                Top {number}
                            </option>
                        ))}
                    </select>

                    <Button type="submit" disabled={busy || !query.trim()}>
                        <SearchIcon size={17} />
                        Search
                    </Button>
                </form>
            </Card>

            <ErrorBox message={error} />

            {busy && <Loading text="Searching knowledge base..." />}

            <div className="space-y-4">
                {results.map((result, index) => (
                    <Card key={result.chunk_id}>
                        <div className="flex flex-wrap justify-between gap-3">
                            <h3 className="font-semibold text-teal-400">
                                {index + 1}. {result.filename}
                            </h3>

                            <span className="text-xs text-slate-400">
                                RRF score: {result.score.toFixed(5)}
                            </span>
                        </div>

                        <p className="mt-4 whitespace-pre-wrap text-sm leading-relaxed text-slate-300">
                            {result.content}
                        </p>

                        <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-500">
                            <span>Page: {result.page_number ?? "N/A"}</span>
                            <span>Semantic rank: {result.semantic_rank ?? "N/A"}</span>
                            <span>Keyword rank: {result.keyword_rank ?? "N/A"}</span>
                        </div>
                    </Card>
                ))}

                {searched && !busy && results.length === 0 && (
                    <Card>No matching documents found.</Card>
                )}
            </div>
        </>
    )
}