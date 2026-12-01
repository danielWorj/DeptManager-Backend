import { TestBed } from '@angular/core/testing';

import { Ragservice } from './ragservice';

describe('Ragservice', () => {
  let service: Ragservice;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(Ragservice);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
