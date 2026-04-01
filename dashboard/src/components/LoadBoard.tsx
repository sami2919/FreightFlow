"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  useReactTable,
  getCoreRowModel,
  getSortedRowModel,
  getFilteredRowModel,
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
import { useLoads } from "@/lib/queries";
import { StatusBadge, EquipmentBadge } from "./StatusBadge";
import { TableSkeleton } from "./Skeleton";
import { EmptyState } from "./EmptyState";
import type { Load } from "@/lib/types";

const columns: ColumnDef<Load>[] = [
  {
    accessorKey: "id",
    header: "ID",
    cell: ({ row }) => (
      <span className="font-mono text-xs text-[#A1A1AA]">
        {row.original.id.slice(0, 12)}
      </span>
    ),
  },
  {
    id: "lane",
    header: "Lane",
    cell: ({ row }) => (
      <span>
        {row.original.origin_city}, {row.original.origin_state}{" "}
        <span className="text-[#A1A1AA]">&rarr;</span>{" "}
        {row.original.destination_city}, {row.original.destination_state}
      </span>
    ),
  },
  {
    accessorKey: "equipment_type",
    header: "Equipment",
    cell: ({ row }) => <EquipmentBadge type={row.original.equipment_type} />,
  },
  {
    accessorKey: "loadboard_rate",
    header: "Rate",
    cell: ({ row }) => (
      <span className="font-mono">
        ${row.original.loadboard_rate.toLocaleString("en-US", { minimumFractionDigits: 2 })}
      </span>
    ),
  },
  {
    accessorKey: "rate_per_mile",
    header: "RPM",
    cell: ({ row }) => (
      <span className="font-mono text-[#A1A1AA]">
        ${row.original.rate_per_mile.toFixed(2)}/mi
      </span>
    ),
  },
  {
    accessorKey: "miles",
    header: "Miles",
    cell: ({ row }) => (
      <span className="font-mono">{row.original.miles.toLocaleString()}</span>
    ),
  },
  {
    accessorKey: "status",
    header: "Status",
    cell: ({ row }) => <StatusBadge status={row.original.status} />,
  },
  {
    accessorKey: "pickup_datetime",
    header: "Pickup",
    cell: ({ row }) => (
      <span className="text-sm text-[#A1A1AA]">
        {new Date(row.original.pickup_datetime).toLocaleDateString("en-US", {
          month: "short",
          day: "numeric",
          hour: "2-digit",
          minute: "2-digit",
        })}
      </span>
    ),
  },
];

export function LoadBoard() {
  const { data: loads, isLoading } = useLoads();
  const [sorting, setSorting] = useState<SortingState>([]);
  const router = useRouter();

  const table = useReactTable({
    data: loads ?? [],
    columns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
  });

  if (isLoading) {
    return <TableSkeleton rows={8} cols={8} />;
  }

  if (!loads || loads.length === 0) {
    return (
      <EmptyState
        title="No loads available"
        description="Loads will appear here when posted by shippers. Check back soon."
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
                  {header.column.getIsSorted() === "asc" ? " \u2191" : ""}
                  {header.column.getIsSorted() === "desc" ? " \u2193" : ""}
                </TableHead>
              ))}
            </TableRow>
          ))}
        </TableHeader>
        <TableBody>
          {table.getRowModel().rows.map((row) => (
            <TableRow
              key={row.id}
              className="border-[#1A1A1A] cursor-pointer transition-colors-fast hover:bg-[#1A1A1A] focus-within:bg-[#1A1A1A]"
              onClick={() => router.push(`/loads/${row.original.id}`)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  router.push(`/loads/${row.original.id}`);
                }
              }}
              tabIndex={0}
              role="link"
              aria-label={`Load ${row.original.id.slice(0, 12)}: ${row.original.origin_city} to ${row.original.destination_city}`}
            >
              {row.getVisibleCells().map((cell) => (
                <TableCell key={cell.id}>
                  {flexRender(cell.column.columnDef.cell, cell.getContext())}
                </TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}
