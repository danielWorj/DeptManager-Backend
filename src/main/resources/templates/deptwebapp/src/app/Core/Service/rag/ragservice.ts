import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import {
  RagDepartement,
  RagDocument,
  RagUploadResponse,
  RagQuery,
  RagResponse,
  RagStats,
  RagServerResponse,
} from '../../Model/RAG/ragmodel';
import { DeptManager } from '../../Constant/EndPoints';



@Injectable({
  providedIn: 'root',
})
export class RagService {

  constructor(private http: HttpClient) {}

  // ══════════════════════════════════════════════════════════════════════════
  //  DÉPARTEMENTS  (lecture seule — table gérée par Java)
  // ══════════════════════════════════════════════════════════════════════════

  /** Récupère tous les départements */
  getAllDepartements(): Observable<RagDepartement[]> {
    return this.http.get<RagDepartement[]>(DeptManager.Departement.all);
  }

  /** Récupère tous les documents d'un département */
  getDocumentsByDepartement(id: number): Observable<RagDocument[]> {
    return this.http.get<RagDocument[]>(
      `${DeptManager.Departement.docs}${id}/documents`
    );
  }

  /** Récupère les stats ChromaDB d'un département (nb chunks indexés) */
  getStatsDepartement(id: number): Observable<RagStats> {
    return this.http.get<RagStats>(
      `${DeptManager.Departement.stats}${id}/stats`
    );
  }

  // ══════════════════════════════════════════════════════════════════════════
  //  DOCUMENTS
  // ══════════════════════════════════════════════════════════════════════════

  /** Récupère tous les documents (tous départements confondus) */
  getAllDocuments(): Observable<RagDocument[]> {
    return this.http.get<RagDocument[]>(DeptManager.Document.all);
  }

  /** Récupère un document par son id */
  getDocumentById(id: number): Observable<RagDocument> {
    return this.http.get<RagDocument>(`${DeptManager.Document.byId}${id}`);
  }

  /**
   * Crée un document et lance la vectorisation en arrière-plan.
   *
   * @param nom           Nom lisible du document (ex: "Cours_Algo_L1")
   * @param departementId Id du département auquel appartient le document
   * @param file          Fichier PDF sélectionné par l'utilisateur
   */
  createDocument(
    nom: string,
    departementId: number,
    file: File
  ): Observable<RagUploadResponse> {
    const formData = new FormData();
    formData.append('nom',            nom);
    formData.append('departement_id', String(departementId));
    formData.append('file',           file);

    return this.http.post<RagUploadResponse>(
      DeptManager.Document.create,
      formData
    );
  }

  /**
   * Supprime un document : fichier physique + entrée BDD + vecteurs ChromaDB.
   */
  deleteDocument(id: number): Observable<RagServerResponse> {
    return this.http.delete<RagServerResponse>(
      `${DeptManager.Document.delete}${id}`
    );
  }

  // ══════════════════════════════════════════════════════════════════════════
  //  RAG — QUESTIONS / RÉPONSES
  // ══════════════════════════════════════════════════════════════════════════

  /**
   * Pose une question au moteur RAG en ciblant un département précis.
   * La réponse est générée uniquement à partir des documents du département.
   *
   * @param question      Texte de la question posée par l'utilisateur
   * @param departementId Id du département sélectionné
   */
  ask(question: string, departementId: number): Observable<RagResponse> {
    const body: RagQuery = {
      question,
      departement_id: departementId,
    };
    return this.http.post<RagResponse>(DeptManager.Query.ask, body);
  }
}