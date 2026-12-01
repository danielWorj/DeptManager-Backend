package com.example.DeptManager.CONTROLLER.Scolarite;

import com.example.DeptManager.DTO.DocumentDTO;
import com.example.DeptManager.DTO.MatiereDTO;
import com.example.DeptManager.DTO.RepartitionDTO;
import com.example.DeptManager.DTO.SemestreDTO;
import com.example.DeptManager.ENTITY.Scolarite.AnneeAcademique;
import com.example.DeptManager.ENTITY.Scolarite.Documentation.Document;
import com.example.DeptManager.ENTITY.Scolarite.Matiere;
import com.example.DeptManager.ENTITY.Scolarite.Repartition;
import com.example.DeptManager.ENTITY.Server.ServerReponse;
import com.example.DeptManager.ENTITY.Structure.Filiere;
import com.example.DeptManager.ENTITY.Structure.Semestre;
import com.example.DeptManager.REPOSITORY.Scolarite.*;
import com.example.DeptManager.REPOSITORY.Structure.DepartementRepository;
import com.example.DeptManager.REPOSITORY.Structure.FiliereRepository;
import com.example.DeptManager.REPOSITORY.Structure.NiveauRepository;
import com.example.DeptManager.REPOSITORY.Utilisateur.EnseignantRepository;
import com.example.DeptManager.SERVICE.CloudinaryService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Sort;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.multipart.MultipartFile;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Objects;

@Controller
public class ScolariteControllerImpl implements ScolariteControllerInt {
    @Autowired
    private MatiereRepository matiereRepository;
    @Autowired
    private DepartementRepository departementRepository;
    @Autowired
    private FiliereRepository filiereRepository;
    @Autowired
    private DocumentRepository documentRepository;
    @Autowired
    private TypeDocumentRepository typeDocumentRepository;
    @Autowired
    private AnneeAcademiqueRepository anneeAcademiqueRepository;
    @Autowired
    private NiveauRepository niveauRepository;
    @Autowired
    private EnseignantRepository enseignantRepository;
    @Autowired
    private RepartitionRepository repartitionRepository;
    @Autowired
    private SemestreRepository semestreRepository;
    @Autowired private CloudinaryService cloudinaryService;


    private static String folderFile = System.getProperty("user.dir")+"/src/main/resources/templates/deptwebapp/public/assets/file"; //chemin a déinir

    @Override
    public ResponseEntity<List<Matiere>> findAllMatiere() {
        return ResponseEntity.ok(this.matiereRepository.findAll());
    }

    @Override
    public ResponseEntity<List<Matiere>> findAllMatiereByDepartement(Integer id) {
        return ResponseEntity.ok(
                this.matiereRepository.findByDepartement(
                        this.departementRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Matiere>> findAllMatiereByFiliere(Integer id) {
        Filiere filiere = this.filiereRepository.findById(id).orElse(null);
        return ResponseEntity.ok(
                this.matiereRepository.findByDepartement(
                        filiere.getDepartement()
                )
        );
    }

    @Override
    public ResponseEntity<ServerReponse> createMatiere(String matiere) {
        MatiereDTO matiereDTO = new ObjectMapper().readValue(matiere, MatiereDTO.class);

        Matiere matiereDB = new Matiere();

        matiereDB.setDepartement(this.departementRepository.findById(matiereDTO.getDepartement()).orElse(null));
        matiereDB.setIntitule(matiereDTO.getIntitule());
        matiereDB.setCode(matiereDTO.getCode());
        matiereDB.setCredit(matiereDTO.getCredit());
        matiereDB.setSeance(matiereDTO.getSeance());

        this.matiereRepository.save(matiereDB);
        return ResponseEntity.ok(new ServerReponse("Creation de la matiere", true));
    }

    @Override
    public ResponseEntity<ServerReponse> updateMatiere(String matiere) {
        return null;
    }

    @Override
    public ResponseEntity<ServerReponse> deleteMatiere(Integer id) {
        this.matiereRepository.deleteById(id);
        return ResponseEntity.ok(new ServerReponse("suppression de la matiere", true));
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocument() {
        return ResponseEntity.ok(this.documentRepository.findAll(Sort.by(Sort.Direction.DESC, "id")));
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByMatiere(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByMatiere(
                        this.matiereRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByTypeDoc(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByTypeDocument(
                        this.typeDocumentRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByDepartement(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByDepartement(
                        this.departementRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByFiliere(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByFiliere(
                        this.filiereRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByNiveau(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByNiveau(
                        this.niveauRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByEnseignant(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByEnseignant(
                        this.enseignantRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Document>> findAllDocumentByAnnee(Integer id) {
        return ResponseEntity.ok(
                this.documentRepository.findByAnneeAcademique(
                        this.anneeAcademiqueRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<ServerReponse> createDocumentD(String document, MultipartFile file) throws IOException {
        DocumentDTO documentDTO = new ObjectMapper().readValue(document, DocumentDTO.class);

        Document documentDB = new Document();

        documentDB.setDateC(LocalDate.now());

        documentDB.setTypeDocument(
                this.typeDocumentRepository.findById(documentDTO.getTypeDocument()).orElse(null)
        );

        documentDB.setDepartement(
                this.departementRepository.findById(documentDTO.getDepartement()).orElse(null)
        );

        documentDB.setFiliere(
                this.filiereRepository.findById(documentDTO.getFiliere()).orElse(null)
        );

        documentDB.setNiveau(
                this.niveauRepository.findById(documentDTO.getNiveau()).orElse(null)
        );

        documentDB.setEnseignant(
                this.enseignantRepository.findById(documentDTO.getEnseignant()).orElse(null)
        );

        documentDB.setAnneeAcademique(
                this.anneeAcademiqueRepository.findById(documentDTO.getAnneeAcademique()).orElse(null)
        );

        documentDB.setMatiere(
                this.matiereRepository.findById(documentDTO.getMatiere()).orElse(null)
        );

    //VERSION DU STOCKAGE EN LOCAL
//        String fileName = "";
//        if (!file.isEmpty()){
//            //S'il n'y a pas de fichier
//            fileName = file.getOriginalFilename(); // le fichier prend le nom du client
//
//            documentDB.setUrl(fileName);
//
//            System.out.println("le nom du fichier "+ fileName);
//
//            Path path = Paths.get(folderFile,fileName);
//
//            file.transferTo(path);
//
//            System.out.println("fichier enregistre en base de donnee");
//        }
        //APPROCHE DE SAUVEGARDE SUR CLOUDINARY
        if (!file.isEmpty()){
            Map result = this.cloudinaryService.upload(file);
            documentDB.setUrl(result.get("secure_url").toString());
            System.out.println("media enregistre sur cloudinary avec url: "+ result.get("secure_url").toString());
        }



        this.documentRepository.save(documentDB);

        return ResponseEntity.ok(new ServerReponse("Document ajouté avec success",true));
    }

    @Override
    public ResponseEntity<ServerReponse> updateDocumentD(String document , MultipartFile file) throws IOException {
        DocumentDTO documentDTO = new ObjectMapper().readValue(document, DocumentDTO.class);
        Document documentUpdating = this.documentRepository.findById(documentDTO.getId()).orElse(null);

        Document documentDB = new Document();
        if (Objects.nonNull(documentUpdating)){

            documentDB.setId(documentUpdating.getId());
            documentDB.setDateC(documentUpdating.getDateC());
            documentDB.setTypeDocument(
                    this.typeDocumentRepository.findById(documentDTO.getTypeDocument()).orElse(null)
            );

            documentDB.setDepartement(
                    this.departementRepository.findById(documentDTO.getDepartement()).orElse(null)
            );

            documentDB.setFiliere(
                    this.filiereRepository.findById(documentDTO.getFiliere()).orElse(null)
            );

            documentDB.setNiveau(
                    this.niveauRepository.findById(documentDTO.getNiveau()).orElse(null)
            );

            documentDB.setEnseignant(
                    this.enseignantRepository.findById(documentDTO.getEnseignant()).orElse(null)
            );

            documentDB.setAnneeAcademique(
                    this.anneeAcademiqueRepository.findById(documentDTO.getAnneeAcademique()).orElse(null)
            );

            documentDB.setMatiere(
                    this.matiereRepository.findById(documentDTO.getMatiere()).orElse(null)
            );


            String fileName = "";
            if (!file.isEmpty()){
                //S'il n'y a pas de fichier
                fileName = file.getOriginalFilename(); // le fichier prend le nom du client

                documentDB.setUrl(fileName);

                System.out.println("le nom du fichier "+ fileName);

                Path path = Paths.get(folderFile,fileName);

                file.transferTo(path);

                System.out.println("fichier enregistre en base de donnee");
            }

            this.documentRepository.save(documentDB);

            return ResponseEntity.ok(new ServerReponse("Document mis a jour  avec success",true));
        }else {
            return ResponseEntity.ok(new ServerReponse("Erreur de mise a jour du Document",true));

        }
    }

    @Override
    public ResponseEntity<ServerReponse> deleteDocument(Integer id) {
        this.documentRepository.deleteById(id);
        return ResponseEntity.ok(new ServerReponse("Document supprime avec success", true));
    }

    @Override
    public ResponseEntity<List<Repartition>> getAllRepartition() {
        return ResponseEntity.ok(this.repartitionRepository.findAll(Sort.by(Sort.Direction.DESC,"id")));
    }

    @Override
    public ResponseEntity<ServerReponse> createRepartition(String repartition) {
        RepartitionDTO repartitionDTO = new ObjectMapper().readValue(repartition,RepartitionDTO.class);
        Repartition repartitionDB = new Repartition();

        repartitionDB.setEnseignant(this.enseignantRepository.findById(repartitionDTO.getEnseignant()).orElse(null));
        repartitionDB.setNiveau(this.niveauRepository.findById(repartitionDTO.getNiveau()).orElse(null));
        repartitionDB.setFiliere(this.filiereRepository.findById(repartitionDTO.getFiliere()).orElse(null));
        repartitionDB.setSemestre(this.semestreRepository.findById(repartitionDTO.getSemestre()).orElse(null));
        repartitionDB.setMatiere(this.matiereRepository.findById(repartitionDTO.getMatiere()).orElse(null));

        this.repartitionRepository.save(repartitionDB);
        return ResponseEntity.ok(new ServerReponse("repartition cree avec success", true));
    }

    @Override
    public ResponseEntity<ServerReponse> updateRepartition(String repartition) {
        RepartitionDTO repartitionDTO = new ObjectMapper().readValue(repartition,RepartitionDTO.class);
        Repartition repartitionUpdating = this.repartitionRepository.findById(repartitionDTO.getId()).orElse(null);

        if (Objects.nonNull(repartitionUpdating)){
            Repartition repartitionDB = new Repartition();

            repartitionDB.setEnseignant(this.enseignantRepository.findById(repartitionDTO.getEnseignant()).orElse(null));
            repartitionDB.setNiveau(this.niveauRepository.findById(repartitionDTO.getNiveau()).orElse(null));
            repartitionDB.setFiliere(this.filiereRepository.findById(repartitionDTO.getFiliere()).orElse(null));
            repartitionDB.setSemestre(this.semestreRepository.findById(repartitionDTO.getSemestre()).orElse(null));
            repartitionDB.setMatiere(this.matiereRepository.findById(repartitionDTO.getMatiere()).orElse(null));

            this.repartitionRepository.save(repartitionDB);
            return ResponseEntity.ok(new ServerReponse("repartition mis a jour avec success", true));

        }else{
            return ResponseEntity.ok(new ServerReponse("Erreur de mise a jour repartition", true));
        }
    }

    @Override
    public ResponseEntity<ServerReponse> deleteRepartition(Integer id) {
        this.repartitionRepository.deleteById(id);
        return ResponseEntity.ok(new ServerReponse("delete repartition successfully",true));
    }

    @Override
    public ResponseEntity<List<Repartition>> findAllRepartitionByEnseignant(Integer id) {
        return ResponseEntity.ok(
                this.repartitionRepository.findByEnseignant(
                        this.enseignantRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Repartition>> findAllRepartitionByFiliere(Integer id) {
        return ResponseEntity.ok(
                this.repartitionRepository.findByFiliere(
                        this.filiereRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Repartition>> findAllRepartitionByMatiere(Integer id) {
        return ResponseEntity.ok(
                this.repartitionRepository.findByMatiere(
                        this.matiereRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Repartition>> findAllRepartitionBySemestre(Integer id) {
        return ResponseEntity.ok(
                this.repartitionRepository.findBySemestre(
                        this.semestreRepository.findById(id).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Repartition>> findAllRepartitionByFiliereAndNiveau(Integer idF, Integer idN) {
        return ResponseEntity.ok(
                this.repartitionRepository.findByFiliereAndNiveau(
                        this.filiereRepository.findById(idF).orElse(null),
                        this.niveauRepository.findById(idN).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Repartition>> findAllRepartitionByFiliereAndNiveauAndSemestre(Integer idF, Integer idN, Integer idS) {
        return ResponseEntity.ok(
                this.repartitionRepository.findByFiliereAndNiveauAndSemestre(
                        this.filiereRepository.findById(idF).orElse(null),
                        this.niveauRepository.findById(idN).orElse(null),
                        this.semestreRepository.findById(idS).orElse(null)
                )
        );
    }

    @Override
    public ResponseEntity<List<Semestre>> findAllSemestre() {
        return ResponseEntity.ok(
                this.semestreRepository.findAll(Sort.by(Sort.Direction.DESC,"id"))
        );
    }

    @Override
    public ResponseEntity<List<Semestre>> findAllSemestreByAnnee(Integer id) {
        return ResponseEntity.ok(
            this.semestreRepository.findByAnneeAcademique(
                    this.anneeAcademiqueRepository.findById(id).orElse(null)
            )
        );
    }

    @Override
    public ResponseEntity<ServerReponse> createSemestre(String semestre) {
        SemestreDTO semestreDTO =  new ObjectMapper().readValue(semestre, SemestreDTO.class);

        Semestre semestreDB = new Semestre();

        semestreDB.setIntitule(semestreDTO.getIntitule());
        semestreDB.setAnneeAcademique(
                this.anneeAcademiqueRepository.findById(semestreDTO.getAnneeAcademique()).orElse(null)
        );

        this.semestreRepository.save(semestreDB);
        return ResponseEntity.ok(new ServerReponse("semestre creee", true));
    }

    @Override
    public ResponseEntity<ServerReponse> updateSemestre(String semestre) {
        SemestreDTO semestreDTO =  new ObjectMapper().readValue(semestre, SemestreDTO.class);
        Semestre semestreUpdating = this.semestreRepository.findById(semestreDTO.getId()).orElse(null);

        if (Objects.nonNull(semestreUpdating)){
            Semestre semestreDB = new Semestre();

            semestreDB.setIntitule(semestreDTO.getIntitule());
            semestreDB.setId(semestreUpdating.getId());
            semestreDB.setAnneeAcademique(
                    this.anneeAcademiqueRepository.findById(semestreDTO.getAnneeAcademique()).orElse(null)
            );

            this.semestreRepository.save(semestreDB);
            return ResponseEntity.ok(new ServerReponse("semestre mis a jour ", true));
        }else{
            return ResponseEntity.ok(new ServerReponse("Erreur de mise a jour du semestre ", true));

        }

    }

    @Override
    public ResponseEntity<ServerReponse> deleteSemestre(Integer id) {
        this.semestreRepository.deleteById(id);
        return ResponseEntity.ok(new ServerReponse("Semestre supprime avec success ", true));

    }

    @Override
    public ResponseEntity<List<AnneeAcademique>> findAllAnneeAcademique() {
        return ResponseEntity.ok(this.anneeAcademiqueRepository.findAll());
    }

    @Override
    public ResponseEntity<ServerReponse> activerAnneeAcademique(Integer id) {
        AnneeAcademique anneeAcademique = this.anneeAcademiqueRepository.findById(id).orElse(null);
        AnneeAcademique anneeAcademiqueActif = this.anneeAcademiqueRepository.findByStatusIsTrue().orElse(null);

        anneeAcademiqueActif.setStatus(false);

        anneeAcademique.setStatus(true);

        this.anneeAcademiqueRepository.save(anneeAcademique);
        this.anneeAcademiqueRepository.save(anneeAcademiqueActif);

        return ResponseEntity.ok(new ServerReponse("Annee academique active", true));
    }

    @Override
    public ResponseEntity<ServerReponse> createAnneeAcademique(String annee) {
        AnneeAcademique anneeAcademique = new ObjectMapper().readValue(annee,AnneeAcademique.class);
       anneeAcademique.setStatus(false);
        this.anneeAcademiqueRepository.save(anneeAcademique);
        return ResponseEntity.ok(new ServerReponse("Nouvelle Annee academique", true));
    }

    @Override
    public ResponseEntity<ServerReponse> updateAnneeAcademique(String annee) {
        AnneeAcademique anneeAcademique = new ObjectMapper().readValue(annee,AnneeAcademique.class);
        AnneeAcademique anneeAcademiqueDB = this.anneeAcademiqueRepository.findById(anneeAcademique.getId()).orElse(null);
        anneeAcademique.setId(anneeAcademiqueDB.getId());
        this.anneeAcademiqueRepository.save(anneeAcademique);
        return ResponseEntity.ok(new ServerReponse("Annee academique mis a jour avec success", true));
    }

    @Override
    public ResponseEntity<ServerReponse> deleteAnneeAcademique(Integer id) {
        this.anneeAcademiqueRepository.deleteById(id);
        return ResponseEntity.ok(new ServerReponse("Annee academique supprime avec succes", true));
    }


}
