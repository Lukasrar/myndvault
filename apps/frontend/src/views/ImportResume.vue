

<template>
  <div class="page import-page">
    <div class="page-heading">
      <div>
        <p class="eyebrow">Import Profile</p>
        <h1>Build your professional memory</h1>
        <p class="page-intro">
          Import your career history, projects, skills and achievements to create a structured,
          evidence-based knowledge vault you can explore and grow over time.
        </p>
      </div>
      <div class="privacy-card">
        <i class="pi pi-shield" aria-hidden="true"></i>
        <div>
          <strong>Private by design</strong>
          <span>Your data stays on your machine.</span>
        </div>
      </div>
    </div>

    <div class="import-grid">
      <section class="panel import-panel" aria-labelledby="import-title">
        <h2 id="import-title" class="panel-title">Import your profile</h2>
        <p class="panel-description">
          Add your professional documents and let Myndvault extract and organize your knowledge.
        </p>

        <div
          class="dropzone"
        >
          <span class="upload-icon"><i class="pi pi-upload" aria-hidden="true"></i></span>
          <p class="dropzone-title">
            <span>Drop your files here</span>
            <label class="file-picker">
              browse files
              <input
                type="file"
                accept=".pdf,.doc,.docx,.txt,.md"
                multiple
                aria-label="Browse professional profile files"
              />
            </label>
          </p>
          <div class="format-list" aria-label="Supported file formats">
            <span class="format-chip"><i class="pi pi-file-pdf" aria-hidden="true"></i> PDF</span>
          </div>
        </div>
      </section>

      <section class="panel info-panel" aria-labelledby="extract-title">
          <h2 id="extract-title" class="panel-title">What we extract</h2>
          <div class="extract-list">
            <div class="extract-item">
              <i class="pi pi-briefcase" aria-hidden="true"></i>
              <div><strong>Professional Experience</strong><span>Roles, companies, responsibilities and impact.</span></div>
            </div>
            <div class="extract-item">
              <i class="pi pi-folder" aria-hidden="true"></i>
              <div><strong>Projects</strong><span>Key projects, context, tech stack and results.</span></div>
            </div>
            <div class="extract-item">
              <i class="pi pi-code" aria-hidden="true"></i>
              <div><strong>Skills</strong><span>Technical and professional skills.</span></div>
            </div>
            <div class="extract-item">
              <i class="pi pi-trophy" aria-hidden="true"></i>
              <div><strong>Achievements</strong><span>Milestones, metrics and recognition.</span></div>
            </div>
          </div>
      </section>
  
    </div>

    <section class="panel tips-panel" aria-labelledby="tips-title">
      <h2 id="tips-title" class="panel-title">Tips for a better result</h2>
      <div class="tips-grid">
        <div class="tip-item">
          <span class="tip-icon"><i class="pi pi-file" aria-hidden="true"></i></span>
          <div><strong>Use your latest resume</strong><span>A great starting point for your profile.</span></div>
        </div>
        <div class="tip-item">
          <span class="tip-icon"><i class="pi pi-folder" aria-hidden="true"></i></span>
          <div><strong>Add context documents</strong><span>Projects, case studies, or notes.</span></div>
        </div>
        <div class="tip-item">
          <span class="tip-icon"><i class="pi pi-calendar" aria-hidden="true"></i></span>
          <div><strong>Keep it up to date</strong><span>Re-import anytime your profile changes.</span></div>
        </div>
      </div>
    </section>
  </div>
</template>


<script setup lang="ts">
import { ref } from 'vue'
import { useToast } from 'primevue'; 

const toast = useToast()
const fu = ref()

const upload = () => {
  fu.value.upload()
}

const onUpload = () => {
  toast.add({ severity: 'info', summary: 'Success', detail: 'File Uploaded', life: 3000 });
}

</script>