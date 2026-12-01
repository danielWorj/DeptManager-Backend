import { Component, signal, OnInit, computed } from '@angular/core';
import { FormBuilder, FormControl, FormGroup, ReactiveFormsModule, Validators } from '@angular/forms';
import { DatePipe } from '@angular/common';
import { RagService } from '../../../Core/Service/rag/ragservice';
import { RagDepartement, RagDocument } from '../../../Core/Model/RAG/ragmodel';


// ── Types UI ──────────────────────────────────────────────────────────────────

export type ToastType = 'success' | 'error' | 'info' | 'warning';

export interface Toast {
  id:      number;
  type:    ToastType;
  message: string;
  icon:    string;
  visible: boolean;
}

// ── Composant ─────────────────────────────────────────────────────────────────

@Component({
  selector:    'app-archivage',
  imports:     [ReactiveFormsModule, DatePipe],
  templateUrl: './archivage.html',
  styleUrl:    './archivage.css',
})
export class Archivage implements OnInit {

  // ── Formulaire upload ────────────────────────────────────────────────────────
  documentForm!: FormGroup;

  constructor(
    private fb:         FormBuilder,
    private ragService: RagService,
  ) {
    this.documentForm = this.fb.group({
      nom:          new FormControl('', Validators.required),
      departement:  new FormControl('', Validators.required),
    });
  }

  ngOnInit(): void {
    this.loadDepartements();
    this.loadAllDocuments();
  }

  // ── Données ──────────────────────────────────────────────────────────────────

  listDepartement   = signal<RagDepartement[]>([]);
  listDocument      = signal<RagDocument[]>([]);
  listDocumentSave  = signal<RagDocument[]>([]);
  selectedDocument  = signal<RagDocument | null>(null);

  // ── Computed : nombre de docs par département ─────────────────────────────

  countByDept = computed(() => {
    const map = new Map<number, number>();
    for (const doc of this.listDocumentSave()) {
      const id = doc.departementId;
      if (id != null) map.set(id, (map.get(id) ?? 0) + 1);
    }
    return map;
  });

  getCountForDept(id: number): number {
    return this.countByDept().get(id) ?? 0;
  }

  // ── État UI ──────────────────────────────────────────────────────────────────

  showModal      = signal<boolean>(false);
  isSubmitting   = signal<boolean>(false);
  submitSuccess  = signal<boolean>(false);
  submitError    = signal<boolean>(false);
  activeDept     = signal<number | null>(null);

  isLoadingList    = signal<boolean>(false);
  isLoadingFilters = signal<boolean>(false);

  private filterLoadCount = 0;

  private startListLoading():   void { this.isLoadingList.set(true); }
  private stopListLoading():    void { this.isLoadingList.set(false); }

  private startFilterLoading(): void {
    this.filterLoadCount++;
    this.isLoadingFilters.set(true);
  }
  private stopFilterLoading(): void {
    this.filterLoadCount = Math.max(0, this.filterLoadCount - 1);
    if (this.filterLoadCount === 0) this.isLoadingFilters.set(false);
  }

  // ── Toasts ───────────────────────────────────────────────────────────────────

  toasts = signal<Toast[]>([]);
  private toastCounter = 0;

  private readonly TOAST_ICONS: Record<ToastType, string> = {
    success: 'bi-check-circle-fill',
    error:   'bi-x-circle-fill',
    info:    'bi-info-circle-fill',
    warning: 'bi-exclamation-triangle-fill',
  };

  showToast(type: ToastType, message: string, duration = 4000): void {
    const id = ++this.toastCounter;
    this.toasts.update(t => [...t, { id, type, message, icon: this.TOAST_ICONS[type], visible: false }]);
    setTimeout(() => {
      this.toasts.update(ts => ts.map(t => t.id === id ? { ...t, visible: true } : t));
    }, 20);
    setTimeout(() => this.removeToast(id), duration);
  }

  removeToast(id: number): void {
    this.toasts.update(ts => ts.map(t => t.id === id ? { ...t, visible: false } : t));
    setTimeout(() => this.toasts.update(ts => ts.filter(t => t.id !== id)), 350);
  }

  // ── Prévisualisation plein écran ──────────────────────────────────────────

  showPreviewModal = signal<boolean>(false);
  previewDoc       = signal<RagDocument | null>(null);

  openPreviewModal(doc: RagDocument): void {
    this.previewDoc.set(doc);
    this.showPreviewModal.set(true);
  }
  closePreviewModal(): void {
    this.showPreviewModal.set(false);
    setTimeout(() => this.previewDoc.set(null), 300);
  }

  // ── Helpers type fichier ──────────────────────────────────────────────────

  getExtension(path: string): string {
    if (!path) return '';
    const clean = path.split('?')[0].split('#')[0];
    return (clean.split('.').pop() ?? '').toLowerCase().trim();
  }

  isPdf(path: string):   boolean { return this.getExtension(path) === 'pdf'; }
  isImage(path: string): boolean {
    return ['jpg','jpeg','png','gif','webp','svg','bmp','avif']
      .includes(this.getExtension(path));
  }

  // ── Chargement des données ────────────────────────────────────────────────

  loadDepartements(): void {
    this.startFilterLoading();
    this.ragService.getAllDepartements().subscribe({
      next: (data: RagDepartement[]) => {
        this.listDepartement.set(data);
        this.stopFilterLoading();
      },
      error: () => {
        this.stopFilterLoading();
        this.showToast('error', 'Impossible de charger les départements.');
      },
    });
  }

  loadAllDocuments(): void {
    this.startListLoading();
    this.ragService.getAllDocuments().subscribe({
      next: (data: RagDocument[]) => {
        this.listDocument.set(data);
        this.listDocumentSave.set(data);
        this.stopListLoading();
      },
      error: () => {
        this.stopListLoading();
        this.showToast('error', 'Impossible de charger la liste des documents.');
      },
    });
  }

  loadDocumentsByDepartement(id: number): void {
    this.startListLoading();
    this.ragService.getDocumentsByDepartement(id).subscribe({
      next: (data: RagDocument[]) => {
        this.listDocument.set(data);
        this.listDocumentSave.set(data);
        this.stopListLoading();
      },
      error: () => {
        this.stopListLoading();
        this.showToast('error', 'Impossible de charger les documents du département.');
      },
    });
  }

  // ── Filtres ───────────────────────────────────────────────────────────────

  filterByDept(deptId: number | null): void {
    this.activeDept.set(deptId);
    this.selectedDocument.set(null);
    if (deptId === null) {
      this.loadAllDocuments();
    } else {
      this.loadDocumentsByDepartement(deptId);
    }
  }

  onSearchInput(event: Event): void {
    const q = (event.target as HTMLInputElement).value.toLowerCase().trim();
    if (!q) {
      this.listDocument.set(this.listDocumentSave());
      return;
    }
    this.listDocument.set(
      this.listDocumentSave().filter(d =>
        d.nom?.toLowerCase().includes(q) ||
        d.departementNom?.toLowerCase().includes(q) ||
        d.departementAbrev?.toLowerCase().includes(q)
      )
    );
  }

  resetFilters(): void {
    this.activeDept.set(null);
    const search = document.getElementById('bkarch-search-input') as HTMLInputElement;
    if (search) search.value = '';
    this.loadAllDocuments();
  }

  // ── Sélection / détail ────────────────────────────────────────────────────

  selectDocument(d: RagDocument): void { this.selectedDocument.set(d); }
  closeDetail():    void                { this.selectedDocument.set(null); }

  // ── Modal création ────────────────────────────────────────────────────────

  openModal(): void {
    this.documentForm.reset();
    this.fileToUpload = null!;
    this.submitSuccess.set(false);
    this.submitError.set(false);
    this.showModal.set(true);
  }
  closeModal(): void { this.showModal.set(false); }

  // ── Upload ────────────────────────────────────────────────────────────────

  fileToUpload!: File;

  selectFile(event: any): void {
    if (event.target.files?.length) {
      this.fileToUpload = event.target.files[0];
    }
  }

  creationDocument(): void {
    if (this.documentForm.invalid) {
      this.documentForm.markAllAsTouched();
      this.showToast('warning', 'Veuillez remplir tous les champs obligatoires.');
      return;
    }
    if (!this.fileToUpload) {
      this.showToast('warning', 'Veuillez sélectionner un fichier PDF.');
      return;
    }

    this.isSubmitting.set(true);
    this.submitSuccess.set(false);
    this.submitError.set(false);

    const { nom, departement } = this.documentForm.value;

    this.ragService.createDocument(nom, Number(departement), this.fileToUpload).subscribe({
      next: () => {
        this.isSubmitting.set(false);
        this.submitSuccess.set(true);
        this.showToast('success', 'Document archivé ! Vectorisation lancée en arrière-plan.');
        this.documentForm.reset();
        this.fileToUpload = null!;
        // Rafraîchir selon le filtre actif
        const dept = this.activeDept();
        dept !== null ? this.loadDocumentsByDepartement(dept) : this.loadAllDocuments();
        setTimeout(() => { this.closeModal(); this.submitSuccess.set(false); }, 1500);
      },
      error: () => {
        this.isSubmitting.set(false);
        this.submitError.set(true);
        this.showToast('error', "Échec de l'archivage. Veuillez réessayer.");
      },
    });
  }

  // ── Suppression ───────────────────────────────────────────────────────────

  confirmDeleteId = signal<number | null>(null);

  askDelete(id: number):  void { this.confirmDeleteId.set(id); }
  cancelDelete():         void { this.confirmDeleteId.set(null); }

  confirmDelete(): void {
    const id = this.confirmDeleteId();
    if (id === null) return;

    this.ragService.deleteDocument(id).subscribe({
      next: () => {
        this.showToast('success', 'Document supprimé avec succès.');
        this.confirmDeleteId.set(null);
        if (this.selectedDocument()?.id === id) this.closeDetail();
        const dept = this.activeDept();
        dept !== null ? this.loadDocumentsByDepartement(dept) : this.loadAllDocuments();
      },
      error: () => {
        this.showToast('error', 'Impossible de supprimer ce document.');
        this.confirmDeleteId.set(null);
      },
    });
  }
}