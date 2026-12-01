// ══════════════════════════════════════════════════════════════════════════════
//  RAG — Modèles / Interfaces
//  Chemin suggéré : src/app/Core/Model/Rag/
// ══════════════════════════════════════════════════════════════════════════════

// ── Département (lecture seule, géré par Java) ────────────────────────────────

export interface RagDepartement {
  id:          number;
  abreviation: string;
  intitule:    string;
  description: string | null;
  motChef:     string | null;
  nomChef:     string | null;
  admission:   string | null;
}

// ── Document archivé ──────────────────────────────────────────────────────────

export type StatutVector = 'pending' | 'done' | 'error';

export interface RagDocument {
  id:               number;
  nom:              string;
  url:    string;
  departementId:    number;
  dateUpload:       string;          // ISO 8601 : "2024-06-01T14:32:00"
  statutVector:     StatutVector;

  // Joints par le backend
  departementNom?:   string;
  departementAbrev?: string;
}

// ── Réponse upload ────────────────────────────────────────────────────────────

export interface RagUploadResponse {
  message:       string;
  document:      RagDocument;
  statutVector:  StatutVector;
}

// ── Requête RAG ───────────────────────────────────────────────────────────────

export interface RagQuery {
  question:       string;
  departement_id: number;
}

// ── Source citée dans une réponse ─────────────────────────────────────────────

export interface RagSource {
  nom:   string;
  page:  number;
  score: number;        // similarité cosinus [0 – 1]
}

// ── Réponse RAG ───────────────────────────────────────────────────────────────

export interface RagResponse {
  answer:  string;
  sources: RagSource[];
}

// ── Stats ChromaDB d'une collection ──────────────────────────────────────────

export interface RagStats {
  departement_id: number;
  collection:     string;         // ex : "dept_3"
  nb_chunks:      number;
}

// ── Réponse générique du serveur Python ──────────────────────────────────────

export interface RagServerResponse {
  message?: string;
  error?:   string;
}