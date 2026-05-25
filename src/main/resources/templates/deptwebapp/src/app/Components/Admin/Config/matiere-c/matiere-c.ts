import { Component, signal } from '@angular/core';
import { FormBuilder, FormControl, FormGroup, ReactiveFormsModule } from '@angular/forms';
import { ScolariteService } from '../../../../Core/Service/Scolarite/scolarite-service';
import { Matiere } from '../../../../Core/Model/Scolarite/Matiere';
import { Departement } from '../../../../Core/Model/Structure/Departement';
import { ConfigService } from '../../../../Core/Service/Config/config-service';
import { ResponseServer } from '../../../../Core/Model/Server/ResponseServer';

@Component({
  selector: 'app-matiere-c',
  imports: [ReactiveFormsModule],
  templateUrl: './matiere-c.html',
  styleUrl: './matiere-c.css',
})
export class MatiereC {
  matiereFb!: FormGroup; 
  constructor(private fb : FormBuilder,private configService: ConfigService, private scolariteService: ScolariteService){
    this.matiereFb = this.fb.group({
      id : new FormControl(),
      intitule : new FormControl(),
      credit : new FormControl(),
      code : new FormControl(),
      seance : new FormControl(),
      departement : new FormControl(),
    }); 

    this.loadPage();
  }

  loadPage(){
    this.getAllMatiere(); 
    this.getAllDepartement(); 
  }

  listMatiere = signal<Matiere[]>([]); 
  getAllMatiere(){
    this.scolariteService.getAllMatiere().subscribe({
      next:(data:Matiere[])=>{
        this.listMatiere.set(data);

        console.log('liste maiere', data);
      }, 
      error:(err)=>{
        console.log('Error fetch list matiere', err); 
      }
    }); 
  }

  listDepartement = signal<Departement[]>([]);
  getAllDepartement(){
    this.configService.getAllDepartement().subscribe({
      next:(data:Departement[])=>{
        this.listDepartement.set(data);
      }, 
      error:(err)=>{
        console.log('Error fetch list departement', err); 
      }
    }); 
  }
  isCreation = signal<boolean>(false); 
  isEdition = signal<boolean>(false); 
  togleToCreation(){
    this.isCreation.set(true); 
    this.isEdition.set(false)
  }

  togleToEdition(m:Matiere){
    this.isCreation.set(false); 
    this.isEdition.set(true); 

     this.matiereFb.patchValue({
        id         : m.id,
        intitule   : m.intitule,
        credit     : m.credit,
        code       : m.code,
        seance     : m.seance,
        departement: m.departement.id  // on envoie l'id pour matcher le <select>
    });
  }

  createMatiere(){
   if (this.isCreation()) {
     const formData = new FormData(); 
      formData.append("matiere",JSON.stringify(this.matiereFb.value)); 

      this.scolariteService.createMatiere(formData).subscribe({
        next:(data:ResponseServer)=>{
          this.getAllMatiere();
          console.log(data.message); 
        }, 
        error:(err)=>{
          console.log('Error create matiere', err); 
        }
      }); 
   }else{
    const formData = new FormData(); 
      formData.append("matiere",JSON.stringify(this.matiereFb.value)); 

      this.scolariteService.updateMatiere(formData).subscribe({
        next:(data:ResponseServer)=>{
          this.getAllMatiere();
          console.log(data.message); 
        }, 
        error:(err)=>{
          console.log('Error update matiere', err); 
        }
      }); 
   }
  }

 

  deleteMatiere(id:number){
     this.scolariteService.deleteMatiere(id).subscribe({
      next:(data:ResponseServer)=>{
        this.getAllMatiere();
        console.log(data.message); 
      }, 
      error:(err)=>{
        console.log('Error delete matiere', err); 
      }
    }); 
  }


}
