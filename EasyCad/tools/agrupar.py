# -*- coding: utf-8 -*-
"""Cada geração vira um componente e um grupo no histórico, com o mesmo nome.

Uso:
    with Peca(design, 'Engrenagem z=40') as peca:
        ... criar tudo dentro de peca.comp ...
"""
import adsk.core
import adsk.fusion

AVISO_SEM_COMPONENTE = ('Este documento é do tipo "Peça" e não aceita componentes. '
                        'A peça foi criada no componente principal, com o histórico agrupado.')


def _nome_livre(nome, usados):
    if nome not in usados:
        return nome
    n = 1
    while '{0} ({1})'.format(nome, n) in usados:
        n += 1
    return '{0} ({1})'.format(nome, n)


class Peca:
    def __init__(self, design, nome, pai=None, componente=True):
        self.design = design
        self.nome = nome
        self.pai = pai
        self.componente = componente
        self.comp = None
        self.ocorrencia = None
        self.sem_componente = False
        self._linha = None
        self._inicio = 0

    def __enter__(self):
        design = self.design
        pai = self.pai or design.activeComponent
        # Modelagem direta não tem histórico: não há o que agrupar.
        if design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
            self._linha = design.timeline
            self._inicio = self._linha.markerPosition
        usados = set()
        if self.componente:
            usados.update(c.name for c in design.allComponents)
        if self._linha is not None:
            grupos = self._linha.timelineGroups
            usados.update(grupos.item(i).name for i in range(grupos.count))
        self.nome = _nome_livre(self.nome, usados)
        self.comp = pai
        if self.componente:
            try:
                self.ocorrencia = pai.occurrences.addNewComponent(adsk.core.Matrix3D.create())
                self.comp = self.ocorrencia.component
                self.comp.name = self.nome
            except Exception:
                self.sem_componente = True
        return self

    def __exit__(self, tipo, valor, rastro):
        # Nada foi criado (cancelado ou parâmetro inválido): não deixa componente vazio.
        if self.sem_componente and tipo is None:
            adsk.core.Application.get().userInterface.messageBox(AVISO_SEM_COMPONENTE)
        oc = self.ocorrencia
        if oc is not None:
            c = self.comp
            if not (c.sketches.count or c.bRepBodies.count or c.occurrences.count):
                oc.deleteMe()
                return False
        if self._linha is not None:
            fim = self._linha.markerPosition - 1
            if fim > self._inicio:    # o Fusion só agrupa 2 ou mais itens
                try:
                    self._linha.timelineGroups.add(self._inicio, fim).name = self.nome
                except Exception as erro:
                    print('[EasyCad] Não foi possível agrupar o histórico: {0}'.format(erro))
        return False
