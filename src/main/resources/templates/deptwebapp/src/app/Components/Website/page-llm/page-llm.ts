import {
  Component,
  signal,
  computed,
  inject,
  OnInit,
  ChangeDetectionStrategy,
  ChangeDetectorRef,
  ElementRef,
  ViewChild,
  AfterViewChecked,
} from '@angular/core';
import { RagService }                        from '../../../Core/Service/rag/ragservice';
import { RagDepartement, RagDocument, RagResponse, RagSource } from '../../../Core/Model/RAG/ragmodel';

// ── Types locaux ──────────────────────────────────────────────────────────────

export interface SourceWithScore extends RagSource {
  source: string;   // alias de `nom` pour compatibilité template
}

// ── Composant ─────────────────────────────────────────────────────────────────

@Component({
  selector:          'app-page-llm',
  standalone:        true,
  imports:           [],
  templateUrl:       './page-llm.html',
  styleUrls:         ['./page-llm.css'],
  changeDetection:   ChangeDetectionStrategy.OnPush,
})
export class PageLlm implements OnInit, AfterViewChecked {

  private readonly ragService = inject(RagService);
  private readonly cdr        = inject(ChangeDetectorRef);

  @ViewChild('chatViewport') chatViewport!: ElementRef<HTMLDivElement>;
  @ViewChild('queryTextarea') queryTextarea!: ElementRef<HTMLTextAreaElement>;

  private shouldScrollToBottom = false;

  // ── Données ───────────────────────────────────────────────────────────────
  listDepartement  = signal<RagDepartement[]>([]);
  listDocument     = signal<RagDocument[]>([]);
  listDocSave      = signal<RagDocument[]>([]);

  // ── État UI ───────────────────────────────────────────────────────────────
  activeDept      = signal<number | null>(null);
  searchQuery     = signal<string>('');
  searchResult    = signal<RagResponse | null>(null);
  isLoading       = signal<boolean>(false);
  loadingMessage  = signal<string>('Consultation de la base documentaire…');
  errorMessage    = signal<string | null>(null);
  showResults     = signal<boolean>(false);
  isLoadingDocs   = signal<boolean>(false);

  // ── Computed ──────────────────────────────────────────────────────────────
  readonly sourcesWithScore = computed<SourceWithScore[]>(() => {
    const r = this.searchResult();
    if (!r) return [];
    return [...r.sources]
      .sort((a, b) => b.score - a.score)
      .map(s => ({ ...s, source: s.nom }));
  });

  readonly activeDeptLabel = computed<string>(() => {
    const id   = this.activeDept();
    const dept = this.listDepartement().find(d => d.id === id);
    return dept?.intitule ?? 'Tous les départements';
  });

  // ── Messages de chargement rotatifs ──────────────────────────────────────
  private readonly loadingMessages = [
    'Consultation de la base documentaire…',
    'Analyse sémantique de votre question…',
    'Identification des documents pertinents…',
    'Génération de la synthèse par le LLM…',
  ];
  private loadingInterval?: ReturnType<typeof setInterval>;

  // ── Lifecycle ─────────────────────────────────────────────────────────────
  ngOnInit(): void {
    this.loadDepartements();
    this.loadAllDocuments();
  }

  ngAfterViewChecked(): void {
    if (this.shouldScrollToBottom) {
      this.scrollToBottom();
      this.shouldScrollToBottom = false;
    }
  }

  // ── Chargement données ────────────────────────────────────────────────────
  private loadDepartements(): void {
    this.ragService.getAllDepartements().subscribe({
      next: (data) => { this.listDepartement.set(data); this.cdr.markForCheck(); },
      error: () => {},
    });
  }

  private loadAllDocuments(): void {
    this.isLoadingDocs.set(true);
    this.ragService.getAllDocuments().subscribe({
      next: (data) => {
        this.listDocument.set(data);
        this.listDocSave.set(data);
        this.isLoadingDocs.set(false);
        this.cdr.markForCheck();
      },
      error: () => { this.isLoadingDocs.set(false); this.cdr.markForCheck(); },
    });
  }

  private loadDocsByDept(id: number): void {
    this.isLoadingDocs.set(true);
    this.ragService.getDocumentsByDepartement(id).subscribe({
      next: (data) => {
        this.listDocument.set(data);
        this.listDocSave.set(data);
        this.isLoadingDocs.set(false);
        this.cdr.markForCheck();
      },
      error: () => { this.isLoadingDocs.set(false); this.cdr.markForCheck(); },
    });
  }

  // ── Filtres ───────────────────────────────────────────────────────────────
  selectDept(id: number | null): void {
    this.activeDept.set(id);
    this.showResults.set(false);
    this.searchResult.set(null);
    this.errorMessage.set(null);
    if (id === null) {
      this.loadAllDocuments();
    } else {
      this.loadDocsByDept(id);
    }
    this.cdr.markForCheck();
  }

  // ── Textarea ──────────────────────────────────────────────────────────────
  onQueryInput(event: Event): void {
    const el = event.target as HTMLTextAreaElement;
    this.searchQuery.set(el.value);
    el.style.height = 'auto';
    el.style.height = Math.min(el.scrollHeight, 220) + 'px';
    this.cdr.markForCheck();
  }

  onEnterKey(event: KeyboardEvent): void {
    if (event.shiftKey) return;
    event.preventDefault();
    this.doSearch();
  }

  clearQuery(): void {
    this.searchQuery.set('');
    if (this.queryTextarea?.nativeElement) {
      this.queryTextarea.nativeElement.style.height = 'auto';
      this.queryTextarea.nativeElement.focus();
    }
    this.cdr.markForCheck();
  }

  // ── Recherche RAG ─────────────────────────────────────────────────────────
  doSearch(): void {
    const q      = this.searchQuery().trim();
    const deptId = this.activeDept();
    if (!q || !deptId) return;

    this.isLoading.set(true);
    this.showResults.set(false);
    this.errorMessage.set(null);
    this.searchResult.set(null);
    this.shouldScrollToBottom = true;
    this.cdr.markForCheck();

    let idx = 0;
    this.loadingMessage.set(this.loadingMessages[0]);
    this.loadingInterval = setInterval(() => {
      idx = (idx + 1) % this.loadingMessages.length;
      this.loadingMessage.set(this.loadingMessages[idx]);
      this.cdr.markForCheck();
    }, 900);

    this.ragService.ask(q, deptId).subscribe({
      next: (response) => {
        this.clearLoadingInterval();
        this.searchResult.set(response);
        this.isLoading.set(false);
        this.showResults.set(true);
        this.shouldScrollToBottom = true;
        this.cdr.markForCheck();
      },
      error: (err) => {
        this.clearLoadingInterval();
        this.isLoading.set(false);
        this.errorMessage.set(
          err?.error?.error ?? 'Une erreur est survenue. Vérifiez que le serveur IA est démarré.'
        );
        this.shouldScrollToBottom = true;
        this.cdr.markForCheck();
      },
    });
  }

  newSearch(): void {
    this.showResults.set(false);
    this.searchResult.set(null);
    this.errorMessage.set(null);
    this.searchQuery.set('');
    this.cdr.markForCheck();
  }

  // ── Helpers ───────────────────────────────────────────────────────────────
  formatScore(score: number): string {
    return `${Math.round(score * 100)}%`;
  }

  trackByDept(_: number, d: RagDepartement): number    { return d.id; }
  trackByDoc(_: number,  d: RagDocument): number       { return d.id; }
  trackBySource(i: number, s: SourceWithScore): string { return `${s.source}-${s.page}`; }

  isPdf(url: string): boolean {
    return (url ?? '').toLowerCase().includes('.pdf');
  }

  private scrollToBottom(): void {
    try {
      const el = this.chatViewport?.nativeElement;
      if (el) el.scrollTop = el.scrollHeight;
    } catch { /* ignore */ }
  }

  private clearLoadingInterval(): void {
    if (this.loadingInterval) {
      clearInterval(this.loadingInterval);
      this.loadingInterval = undefined;
    }
  }
}