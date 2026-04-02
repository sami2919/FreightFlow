"use client";

import { Fragment, useState } from "react";
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  flexRender,
  type ColumnDef,
  type SortingState,
} from "@tanstack/react-table";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { useCalls } from "@/lib/queries";
import { ClassificationBadge, SentimentBadge } from "./StatusBadge";
import { NegotiationCard } from "./NegotiationCard";
import { TableSkeleton } from "./Skeleton";
import { EmptyState } from "./EmptyState";
import type { Call } from "@/lib/types";

const columns: ColumnDef<Call>[] = [
  {
    accessorKey: "created_at",
    header: "Time",
    cell: ({ row }) => (
      <span className="text-sm text-[#A1A1AA] font-mono">
        {new Date(row.original.created_at).toLocaleTimeString("en-US", {
          hour: "2-digit",
          minute: "2-digit",
        })}
      </span>
    ),
  },
  {
    accessorKey: "agent_type",
    header: "Agent",
    cell: ({ row }) => (
      <Badge variant="outline" className="bg-zinc-800 text-zinc-300 border-zinc-700">
        {row.original.agent_type.replace("_", " ")}
      </Badge>
    ),
  },
  {
    accessorKey: "direction",
    header: "Dir",
    cell: ({ row }) => (
      <span className="text-xs text-[#A1A1AA]">
        {row.original.direction === "inbound" ? "↙" : "↗"}
      </span>
    ),
  },
  {
    accessorKey: "classification",
    header: "Outcome",
    cell: ({ row }) =>
      row.original.classification ? (
        <ClassificationBadge classification={row.original.classification} />
      ) : (
        <span className="text-[#A1A1AA]">—</span>
      ),
  },
  {
    accessorKey: "sentiment",
    header: "Sentiment",
    cell: ({ row }) =>
      row.original.sentiment ? (
        <SentimentBadge sentiment={row.original.sentiment} />
      ) : (
        <span className="text-[#A1A1AA]">—</span>
      ),
  },
  {
    accessorKey: "final_rate",
    header: "Rate",
    cell: ({ row }) =>
      row.original.final_rate ? (
        <span className="font-mono text-amber-400">
          ${row.original.final_rate.toFixed(2)}/mi
        </span>
      ) : (
        <span className="text-[#A1A1AA]">—</span>
      ),
  },
  {
    accessorKey: "duration_seconds",
    header: "Duration",
    cell: ({ row }) => {
      const d = row.original.duration_seconds;
      if (!d) return <span className="text-[#A1A1AA]">—</span>;
      return (
        <span className="font-mono text-sm">
          {Math.floor(d / 60)}:{(d % 60).toString().padStart(2, "0")}
        </span>
      );
    },
  },
  {
    accessorKey: "eval_score",
    header: "Score",
    cell: ({ row }) => {
      const score = row.original.eval_score;
      if (score == null) return <span className="text-[#A1A1AA]">—</span>;
      const color = score >= 70 ? "text-green-400" : score >= 50 ? "text-amber-400" : "text-red-400";
      return <span className={`font-mono font-bold ${color}`}>{score.toFixed(0)}</span>;
    },
  },
];

export function CallLog() {
  const { data: calls, isLoading } = useCalls();
  const [sorting, setSorting] = useState<SortingState>([]);
  const [expandedRow, setExpandedRow] = useState<string | null>(null);

  const table = useReactTable({
    data: calls ?? [],
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
  });

  if (isLoading) {
    return <TableSkeleton rows={6} cols={8} />;
  }

  if (!calls || calls.length === 0) {
    return (
      <EmptyState
        title="No calls yet"
        description="AI agent calls will appear here as they happen. Start a voice session to see live data."
      />
    );
  }

  return (
    <div className="rounded-lg border border-[#1A1A1A] bg-[#111111]">
      <Table>
        <TableHeader>
          {table.getHeaderGroups().map((headerGroup) => (
            <TableRow key={headerGroup.id} className="border-[#1A1A1A] hover:bg-transparent">
              {headerGroup.headers.map((header) => (
                <TableHead
                  key={header.id}
                  className="text-[#A1A1AA] cursor-pointer select-none"
                  onClick={header.column.getToggleSortingHandler()}
                >
                  {flexRender(header.column.columnDef.header, header.getContext())}
                </TableHead>
              ))}
            </TableRow>
          ))}
        </TableHeader>
        <TableBody>
          {table.getRowModel().rows.map((row) => (
            <Fragment key={row.id}>
              <TableRow
                className="border-[#1A1A1A] cursor-pointer transition-colors-fast hover:bg-[#1A1A1A] focus-within:bg-[#1A1A1A]"
                onClick={() =>
                  setExpandedRow(expandedRow === row.original.id ? null : row.original.id)
                }
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setExpandedRow(expandedRow === row.original.id ? null : row.original.id);
                  }
                }}
                tabIndex={0}
              >
                {row.getVisibleCells().map((cell) => (
                  <TableCell key={cell.id}>
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </TableCell>
                ))}
              </TableRow>
              {expandedRow === row.original.id && (
                <TableRow key={`${row.id}-expanded`} className="border-[#1A1A1A]">
                  <TableCell colSpan={columns.length} className="p-4 bg-[#0A0A0A]">
                    <div className="space-y-3">
                      {row.original.negotiation_rounds.length > 0 && (
                        <NegotiationCard
                          rounds={row.original.negotiation_rounds as Array<{
                            round: number;
                            carrier_offer: number;
                            agent_response: number;
                            action: string;
                          }>}
                          finalRate={row.original.final_rate}
                        />
                      )}
                      {row.original.transcript && (
                        <div>
                          <h4 className="text-xs text-[#A1A1AA] mb-1">Transcript</h4>
                          <pre className="text-xs font-mono text-[#A1A1AA] whitespace-pre-wrap max-h-40 overflow-y-auto">
                            {row.original.transcript}
                          </pre>
                        </div>
                      )}
                      {Object.keys(row.original.extracted_params).length > 0 && (
                        <div>
                          <h4 className="text-xs text-[#A1A1AA] mb-1">Extracted Parameters</h4>
                          <pre className="text-xs font-mono text-green-400/70">
                            {JSON.stringify(row.original.extracted_params, null, 2)}
                          </pre>
                        </div>
                      )}
                    </div>
                  </TableCell>
                </TableRow>
              )}
            </Fragment>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
