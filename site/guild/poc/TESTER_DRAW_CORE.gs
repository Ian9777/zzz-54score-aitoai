/**
 * ZZZ 54 Score — Tester Draw Core PoC
 * Algorithm: tester-draw-v1
 *
 * Scope:
 * - Pure candidate selection only.
 * - No doPost(), Sheets, Drive, contact data, file uploads, or deployment endpoint.
 * - Caller MUST validate the frozen candidate pool from the trusted release registry.
 * - Caller MUST hold LockService.getScriptLock() while checking an existing draw and
 *   persisting the first result. Repeated submissions must return the stored result.
 *
 * This file is a prototype, not a production backend.
 */

var TESTER_DRAW_ALGORITHM_VERSION = 'tester-draw-v1';
var TESTER_DRAW_MAX_REJECTIONS = 128;
var TESTER_DRAW_UINT32_RANGE = 4294967296; // 2^32

/**
 * Creates one draw result using a server-side UUID seed.
 *
 * @param {string[]} candidateIds Verified, owned, measured agent IDs.
 * @param {{applicationId:string, snapshotHash:string, toolVersion:string}} context
 * @return {Object} Internal draw record. Keep privateAuditSeed in the private store only.
 */
function testerDrawCore_(candidateIds, context) {
  var seed = Utilities.getUuid();
  var result = testerDrawFromSeed_(candidateIds, context, seed);
  result.privateAuditSeed = seed;
  return result;
}

/**
 * Deterministic core, exposed separately so the index logic can be tested.
 * Do not accept a seed from an untrusted browser in production.
 *
 * @param {string[]} candidateIds
 * @param {{applicationId:string, snapshotHash:string, toolVersion:string}} context
 * @param {string} seed
 * @return {Object}
 */
function testerDrawFromSeed_(candidateIds, context, seed) {
  var ids = testerNormalizeCandidates_(candidateIds);
  var ctx = testerValidateDrawContext_(context);

  if (typeof seed !== 'string' || seed.trim().length < 16) {
    throw new Error('INVALID_DRAW_SEED');
  }

  var poolJson = JSON.stringify(ids);
  var poolHash = testerSha256Hex_(poolJson);
  var sampled = testerUniformIndex_(
    seed,
    ctx.applicationId,
    ctx.snapshotHash,
    ctx.toolVersion,
    poolHash,
    ids.length
  );

  return {
    drawAlgorithmVersion: TESTER_DRAW_ALGORITHM_VERSION,
    toolVersion: ctx.toolVersion,
    applicationId: ctx.applicationId,
    snapshotHash: ctx.snapshotHash,
    candidatePoolHash: poolHash,
    candidateCount: ids.length,
    candidateIds: ids,
    drawIndex: sampled.index,
    selectedAgentId: ids[sampled.index],
    rejectionCounter: sampled.rejectionCounter,
    sampleDigestPrefix: sampled.digestPrefix
  };
}

/**
 * Uniformly maps a SHA-256-derived 32-bit unsigned sample into [0, count).
 * Rejection sampling avoids modulo bias. The counter changes the digest when
 * a sample falls in the small rejected tail of the 2^32 range.
 */
function testerUniformIndex_(seed, applicationId, snapshotHash, toolVersion, poolHash, count) {
  if (!Number.isInteger(count) || count < 1 || count > 200) {
    throw new Error('INVALID_CANDIDATE_COUNT');
  }

  var acceptedLimit = Math.floor(TESTER_DRAW_UINT32_RANGE / count) * count;

  for (var counter = 0; counter < TESTER_DRAW_MAX_REJECTIONS; counter++) {
    var material = [
      TESTER_DRAW_ALGORITHM_VERSION,
      seed,
      applicationId,
      snapshotHash,
      toolVersion,
      poolHash,
      String(counter)
    ].join('|');

    var digestHex = testerSha256Hex_(material);
    var sample = parseInt(digestHex.slice(0, 8), 16);

    if (!Number.isSafeInteger(sample) || sample < 0 || sample >= TESTER_DRAW_UINT32_RANGE) {
      throw new Error('INVALID_RANDOM_SAMPLE');
    }

    if (sample < acceptedLimit) {
      return {
        index: sample % count,
        rejectionCounter: counter,
        digestPrefix: digestHex.slice(0, 16)
      };
    }
  }

  // Fail closed. Never fall back to Math.random() or browser-side randomness.
  throw new Error('RANDOM_SAMPLE_REJECTION_LIMIT');
}

function testerNormalizeCandidates_(candidateIds) {
  if (!Array.isArray(candidateIds) || candidateIds.length < 1 || candidateIds.length > 200) {
    throw new Error('INVALID_CANDIDATE_LIST');
  }

  var ids = candidateIds.map(function (id) {
    if (typeof id !== 'string') throw new Error('INVALID_AGENT_ID');
    var normalized = id.trim();
    if (!/^[a-z0-9_]+$/.test(normalized)) throw new Error('INVALID_AGENT_ID');
    return normalized;
  }).sort();

  for (var i = 1; i < ids.length; i++) {
    if (ids[i] === ids[i - 1]) throw new Error('DUPLICATE_AGENT_ID');
  }

  return ids;
}

function testerValidateDrawContext_(context) {
  if (!context || typeof context !== 'object') throw new Error('INVALID_DRAW_CONTEXT');

  var applicationId = String(context.applicationId || '').trim();
  var snapshotHash = String(context.snapshotHash || '').trim().toLowerCase();
  var toolVersion = String(context.toolVersion || '').trim();

  if (!applicationId || applicationId.length > 100) throw new Error('INVALID_APPLICATION_ID');
  if (!/^[a-f0-9]{64}$/.test(snapshotHash)) throw new Error('INVALID_SNAPSHOT_HASH');
  if (!toolVersion || toolVersion.length > 40) throw new Error('INVALID_TOOL_VERSION');

  return {
    applicationId: applicationId,
    snapshotHash: snapshotHash,
    toolVersion: toolVersion
  };
}

function testerSha256Hex_(value) {
  var bytes = Utilities.computeDigest(
    Utilities.DigestAlgorithm.SHA_256,
    String(value),
    Utilities.Charset.UTF_8
  );

  return bytes.map(function (byte) {
    return ('0' + ((byte & 255).toString(16))).slice(-2);
  }).join('');
}

/**
 * Apps Script editor self-test. Uses fixed test seeds for reproducibility.
 * This checks validation, stable ordering, deterministic replay, and range safety.
 * It does NOT replace a deployed concurrency test of LockService.
 *
 * Run manually in the Apps Script editor; this file itself has no deployment entry point.
 */
function testerDrawCoreSelfTest_() {
  var context = {
    applicationId: 'TEST-APPLICATION-0001',
    snapshotHash: testerSha256Hex_('synthetic-full-box-snapshot'),
    toolVersion: 'v70.15'
  };

  var poolSizes = [1, 2, 3, 7, 44, 128];
  var cases = 0;

  poolSizes.forEach(function (size) {
    var candidates = [];
    for (var i = 0; i < size; i++) {
      candidates.push('agent_' + ('000' + i).slice(-3));
    }

    for (var trial = 0; trial < 32; trial++) {
      var seed = 'SYNTHETIC-TEST-SEED-' + size + '-' + trial;
      var first = testerDrawFromSeed_(candidates, context, seed);
      var second = testerDrawFromSeed_(candidates.slice().reverse(), context, seed);

      if (first.drawIndex !== second.drawIndex) throw new Error('UNSTABLE_CANDIDATE_ORDER');
      if (first.selectedAgentId !== second.selectedAgentId) throw new Error('UNSTABLE_SELECTED_AGENT');
      if (first.drawIndex < 0 || first.drawIndex >= size) throw new Error('DRAW_INDEX_OUT_OF_RANGE');
      if (candidates.indexOf(first.selectedAgentId) < 0) throw new Error('SELECTED_AGENT_NOT_IN_POOL');
      cases++;
    }
  });

  testerAssertThrows_(function () { testerDrawFromSeed_([], context, 'SYNTHETIC-TEST-SEED-EMPTY'); }, 'INVALID_CANDIDATE_LIST');
  testerAssertThrows_(function () { testerDrawFromSeed_(['miyabi', 'miyabi'], context, 'SYNTHETIC-TEST-SEED-DUP'); }, 'DUPLICATE_AGENT_ID');
  testerAssertThrows_(function () { testerDrawFromSeed_(['miyabi'], context, 'SYNTHETIC-TEST-SEED-SHORT'); }, 'INVALID_DRAW_SEED');

  return {
    ok: true,
    deterministicCases: cases,
    validationCases: 3,
    note: 'Synthetic logic tests only; Apps Script LockService concurrency and real deployment remain untested.'
  };
}

function testerAssertThrows_(fn, expectedCode) {
  var thrown = false;
  try {
    fn();
  } catch (error) {
    thrown = String(error && error.message || error).indexOf(expectedCode) >= 0;
  }
  if (!thrown) throw new Error('EXPECTED_ERROR_NOT_THROWN: ' + expectedCode);
}
