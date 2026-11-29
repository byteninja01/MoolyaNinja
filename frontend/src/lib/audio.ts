const WAV_SAMPLE_RATE = 16000;

export async function convertAudioBlobToWav(audioBlob: Blob): Promise<Blob> {
  const audioContext = new AudioContext();

  try {
    const decodedAudio = await audioContext.decodeAudioData(await audioBlob.arrayBuffer());
    const frameCount = Math.ceil(decodedAudio.duration * WAV_SAMPLE_RATE);
    if (frameCount === 0) {
      throw new Error("The recording contains no audio samples.");
    }

    const offlineContext = new OfflineAudioContext(1, frameCount, WAV_SAMPLE_RATE);
    const source = offlineContext.createBufferSource();
    source.buffer = decodedAudio;
    source.connect(offlineContext.destination);
    source.start();

    const resampledAudio = await offlineContext.startRendering();
    const samples = resampledAudio.getChannelData(0);
    const wavBuffer = new ArrayBuffer(44 + samples.length * 2);
    const header = new DataView(wavBuffer);
    const writeText = (offset: number, value: string) => {
      for (let index = 0; index < value.length; index += 1) {
        header.setUint8(offset + index, value.charCodeAt(index));
      }
    };

    writeText(0, "RIFF");
    header.setUint32(4, wavBuffer.byteLength - 8, true);
    writeText(8, "WAVE");
    writeText(12, "fmt ");
    header.setUint32(16, 16, true);
    header.setUint16(20, 1, true);
    header.setUint16(22, 1, true);
    header.setUint32(24, WAV_SAMPLE_RATE, true);
    header.setUint32(28, WAV_SAMPLE_RATE * 2, true);
    header.setUint16(32, 2, true);
    header.setUint16(34, 16, true);
    writeText(36, "data");
    header.setUint32(40, samples.length * 2, true);

    for (let index = 0; index < samples.length; index += 1) {
      const sample = Math.max(-1, Math.min(1, samples[index]));
      header.setInt16(
        44 + index * 2,
        sample < 0 ? sample * 0x8000 : sample * 0x7fff,
        true
      );
    }

    return new Blob([wavBuffer], { type: "audio/wav" });
  } finally {
    await audioContext.close();
  }
}
