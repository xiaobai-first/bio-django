from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path

import BaseDistribution.views
import ComputeGC.views
import ConsensusSequence.views
import Data.views
import FastqFilter.views
import FastqSummary.views
import NanoPlot.views
import NanoQC.views
import HammingDistance.views
import ParamFibo.views
import ParseMotif.views
import ProbabilityDom.views
import ReverseComplement.views
import Transcriber.views
import Translator.views
import hello.views


urlpatterns = [
    path("", hello.views.index, name="index"),
    path("db", Data.views.db, name="db"),
    path("about", hello.views.about, name="about"),
    path("contact", hello.views.contact, name="contact"),
    path("login", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("logout", hello.views.logout_view, name="logout"),
    path("reversecomplement", ReverseComplement.views.HomeView.as_view(), name="reversecomplement"),
    path("computegc", ComputeGC.views.HomeView.as_view(), name="computegc"),
    path("consensussequence", ConsensusSequence.views.HomeView.as_view(), name="consensussequence"),
    path("basedistribution", BaseDistribution.views.HomeView.as_view(), name="basedistribution"),
    path("transcriber", Transcriber.views.HomeView.as_view(), name="transcriber"),
    path("translator", Translator.views.HomeView.as_view(), name="translator"),
    path("hammingdistance", HammingDistance.views.HomeView.as_view(), name="hammingdistance"),
    path("paramfibo", ParamFibo.views.HomeView.as_view(), name="paramfibo"),
    path("parsemotif", ParseMotif.views.HomeView.as_view(), name="parsemotif"),
    path("probabilitydom", ProbabilityDom.views.HomeView.as_view(), name="probabilitydom"),
    path("fastqsummary", FastqSummary.views.HomeView.as_view(), name="fastqsummary"),
    path("fastqfilter", FastqFilter.views.HomeView.as_view(), name="fastqfilter"),
    path("nanoqc", NanoQC.views.HomeView.as_view(), name="nanoqc"),
    path("nanoplot", NanoPlot.views.HomeView.as_view(), name="nanoplot"),
    path("admin/", admin.site.urls),
    path("dnaupload", Data.views.DNAView.as_view(), name="dnaupload"),
    path("rnaupload", Data.views.RNAView.as_view(), name="rnaupload"),
    path("peptideupload", Data.views.PeptideView.as_view(), name="peptideupload"),
]
